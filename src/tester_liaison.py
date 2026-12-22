"""
Teste si on peut relier les ventes DVF aux diagnostics DPE.

Les deux bases n'ont pas d'identifiant commun. Une vente et un DPE sont
"candidats" s'ils ont :
  1. la même commune et le même type de logement (maison / appartement) ;
  2. une surface proche (écart de 10 % au plus) ;
  3. un DPE fait AVANT la vente (sinon il décrit peut-être un logement rénové) ;
  4. des positions proches (on teste plusieurs distances).

Contrôle : on compare ensuite le numéro de rue de la vente et du DPE. Ce numéro
n'est PAS utilisé pour relier, donc s'il est identique c'est un bon signe.

Utilisation (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\tester_liaison.py
    .venv\\Scripts\\python.exe src\\tester_liaison.py --departement 59 --annee 2024

Le script n'affiche que des chiffres globaux, jamais d'adresse.
"""

import argparse

import duckdb

from lecture import charger_dpe, charger_dvf, chemin_dpe, chemin_dvf, preparer_console

DISTANCES_TESTEES = [20, 50, 100]  # en mètres
ECART_SURFACE_MAX = 0.10  # 10 %


def preparer_tables(con: duckdb.DuckDBPyConnection) -> None:
    # Extension géographique gratuite de DuckDB (téléchargée une seule fois)
    con.execute("INSTALL spatial")
    con.execute("LOAD spatial")
    con.execute("SET geometry_always_xy = true")  # ordre : longitude, latitude

    # Une ligne par vente, uniquement les ventes classiques d'UN seul logement.
    # Une vente occupe souvent plusieurs lignes (parcelles, dépendances) :
    # on regroupe par id_mutation pour ne la compter qu'une fois.
    con.execute("""
        create or replace table ventes as
        with lignes as (
            select * from dvf
            where nature_mutation = 'Vente' and type_local in ('Maison', 'Appartement')
        ),
        par_vente as (
            select id_mutation,
                   any_value(date_mutation)       as date_vente,
                   any_value(valeur_fonciere)     as prix,
                   any_value(code_commune)        as code_commune,
                   any_value(type_local)          as type_local,
                   any_value(surface_reelle_bati) as surface,
                   any_value(adresse_numero)      as numero_rue,
                   avg(longitude)                 as lon,
                   avg(latitude)                  as lat,
                   count(distinct concat_ws('|', type_local, surface_reelle_bati,
                                            coalesce(lot1_numero, ''))) as nb_logements
            from lignes
            group by id_mutation
        )
        select * exclude (lon, lat, nb_logements),
               ST_X(p) as x, ST_Y(p) as y
        from (
            select *, ST_Transform(ST_Point(lon, lat), 'EPSG:4326', 'EPSG:2154') as p
            from par_vente
            where nb_logements = 1 and prix > 0 and surface > 0 and lat is not null
        )
    """)

    # Les DPE utilisables : maison ou appartement, avec une surface
    con.execute("""
        create or replace table dpe_utiles as
        select numero_dpe, etiquette_dpe, date_etablissement_dpe as date_dpe,
               type_batiment, surface_habitable_logement as surface,
               code_insee_ban as code_commune, numero_voie_ban as numero_rue,
               coordonnee_cartographique_x_ban as x, coordonnee_cartographique_y_ban as y
        from dpe
        where type_batiment in ('maison', 'appartement')
          and surface_habitable_logement > 0
    """)

    # Tous les couples (vente, DPE) qui respectent les conditions, jusqu'à la
    # plus grande distance testée
    distance_max = max(DISTANCES_TESTEES)
    con.execute(f"""
        create or replace table candidats as
        select v.id_mutation, d.numero_dpe, d.etiquette_dpe,
               v.numero_rue as numero_vente, d.numero_rue as numero_dpe_rue,
               sqrt(power(v.x - d.x, 2) + power(v.y - d.y, 2)) as distance_m,
               abs(d.surface - v.surface) / v.surface        as ecart_surface,
               v.date_vente - d.date_dpe                      as jours_avant_vente
        from ventes v
        join dpe_utiles d
          on  d.code_commune = v.code_commune
          and d.type_batiment = lower(v.type_local)
          and d.surface between v.surface * (1 - {ECART_SURFACE_MAX})
                            and v.surface * (1 + {ECART_SURFACE_MAX})
          and d.date_dpe <= v.date_vente
          and abs(v.x - d.x) <= {distance_max}
          and abs(v.y - d.y) <= {distance_max}
        where sqrt(power(v.x - d.x, 2) + power(v.y - d.y, 2)) <= {distance_max}
    """)


def resultats_pour_distance(con: duckdb.DuckDBPyConnection, distance: int) -> None:
    print(f"\n=== Distance maximale : {distance} m")
    print(con.sql(f"""
        with c as (select * from candidats where distance_m <= {distance}),
        par_vente as (
            select id_mutation,
                   count(*) as nb_candidats,
                   count(distinct etiquette_dpe) as nb_etiquettes
            from c group by id_mutation
        )
        select
            (select count(*) from ventes) as ventes_testees,
            count(*) as ventes_avec_au_moins_1_dpe,
            round(100.0 * count(*) / (select count(*) from ventes), 1) as pct_reliees,
            count(*) filter (where nb_candidats = 1) as avec_un_seul_dpe,
            count(*) filter (where nb_etiquettes = 1) as etiquette_sans_ambiguite,
            round(100.0 * count(*) filter (where nb_etiquettes = 1) / (select count(*) from ventes), 1)
                as pct_etiquette_sure
        from par_vente
    """))

    # Pour chaque vente, on garde le meilleur DPE : surface la plus proche,
    # puis position la plus proche, puis DPE le plus récent.
    con.execute(f"""
        create or replace table meilleur as
        select * from candidats where distance_m <= {distance}
        qualify row_number() over (
            partition by id_mutation
            order by ecart_surface, distance_m, jours_avant_vente
        ) = 1
    """)
    print("Contrôle : numéro de rue identique entre la vente et le DPE retenu")
    print(con.sql("""
        with n as (
            select regexp_extract(numero_vente, '^[0-9]+')   as a,
                   regexp_extract(numero_dpe_rue, '^[0-9]+') as b
            from meilleur
        )
        select count(*) filter (where a <> '' and b <> '') as comparables,
               count(*) filter (where a <> '' and b <> '' and a = b) as numero_identique,
               round(100.0 * count(*) filter (where a <> '' and b <> '' and a = b)
                     / nullif(count(*) filter (where a <> '' and b <> ''), 0), 1) as pct_identique
        from n
    """))
    print("Étiquettes des ventes reliées (meilleur DPE)")
    print(con.sql("""
        select etiquette_dpe, count(*) as ventes,
               round(median(jours_avant_vente)) as mediane_jours_entre_dpe_et_vente
        from meilleur group by 1 order by 1
    """))


def volume_par_commune(con: duckdb.DuckDBPyConnection, distance: int) -> None:
    """Combien de groupes (commune + type de bien) ont assez de ventes F/G ?"""
    print(f"\n=== Ventes reliées par commune et type de bien (distance {distance} m)")
    print(con.sql(f"""
        with m as (
            select v.code_commune, v.type_local, b.etiquette_dpe
            from (select * from candidats where distance_m <= {distance}
                  qualify row_number() over (partition by id_mutation
                          order by ecart_surface, distance_m, jours_avant_vente) = 1) b
            join ventes v using (id_mutation)
        ),
        g as (
            select code_commune, type_local,
                   count(*) filter (where etiquette_dpe in ('F', 'G')) as ventes_fg,
                   count(*) filter (where etiquette_dpe in ('A', 'B', 'C', 'D')) as ventes_abcd
            from m group by all
        )
        select seuil as minimum_de_ventes_de_chaque_cote,
               count(*) filter (where ventes_fg >= seuil and ventes_abcd >= seuil)
                   as groupes_commune_type_utilisables
        from g, (select unnest([5, 10, 20, 30]) as seuil)
        group by seuil order by seuil
    """))


def main() -> None:
    preparer_console()
    parser = argparse.ArgumentParser(description="Test de liaison DVF <-> DPE")
    parser.add_argument("--departement", default="44")
    parser.add_argument("--annee", type=int, default=2024)
    args = parser.parse_args()

    con = duckdb.connect()
    charger_dvf(con, chemin_dvf(args.departement, args.annee))
    charger_dpe(con, chemin_dpe(args.departement))
    preparer_tables(con)

    for distance in DISTANCES_TESTEES:
        resultats_pour_distance(con, distance)
    volume_par_commune(con, 50)


if __name__ == "__main__":
    main()
