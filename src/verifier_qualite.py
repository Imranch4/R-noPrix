"""
Vérifie la qualité de l'échantillon DVF et DPE d'un département.

Utilisation (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\verifier_qualite.py
    .venv\\Scripts\\python.exe src\\verifier_qualite.py --departement 59 --annee 2024

Le script n'affiche que des chiffres globaux (comptages, pourcentages),
jamais d'adresse.
"""

import argparse

import duckdb

from lecture import charger_dpe, charger_dvf, chemin_dpe, chemin_dvf, preparer_console


def afficher(con: duckdb.DuckDBPyConnection, titre: str, requete: str) -> None:
    print(f"\n=== {titre}")
    print(con.sql(requete))


def qualite_dvf(con: duckdb.DuckDBPyConnection) -> None:
    print("\n##########  DVF : les ventes  ##########")
    afficher(con, "Lignes et ventes distinctes (une vente = un id_mutation)", """
        select count(*) as lignes, count(distinct id_mutation) as ventes from dvf
    """)
    afficher(con, "Le prix est-il le même sur toutes les lignes d'une vente ?", """
        select count(*) as ventes,
               count(*) filter (where nb_prix > 1) as ventes_avec_plusieurs_prix
        from (select id_mutation, count(distinct valeur_fonciere) as nb_prix
              from dvf group by id_mutation)
    """)
    afficher(con, "Nombre de lignes par vente", """
        select case when nb_lignes >= 5 then '5 ou plus' else nb_lignes::varchar end as lignes_par_vente,
               count(*) as ventes
        from (select id_mutation, count(*) as nb_lignes from dvf group by id_mutation)
        group by 1 order by 1
    """)
    afficher(con, "Nature des ventes", """
        select nature_mutation, count(distinct id_mutation) as ventes
        from dvf group by 1 order by 2 desc
    """)
    afficher(con, "Ventes classiques ('Vente') selon le nombre de logements", """
        with logements as (
            select distinct id_mutation, type_local, surface_reelle_bati, lot1_numero
            from dvf
            where nature_mutation = 'Vente' and type_local in ('Maison', 'Appartement')
        ),
        ventes as (
            select id_mutation, count(l.type_local) as nb_logements
            from (select distinct id_mutation from dvf where nature_mutation = 'Vente') v
            left join logements l using (id_mutation)
            group by id_mutation
        )
        select case when nb_logements >= 2 then '2 ou plus' else nb_logements::varchar end
                   as logements_dans_la_vente,
               count(*) as ventes
        from ventes group by 1 order by 1
    """)
    afficher(con, "Valeurs manquantes (lignes Maison ou Appartement)", """
        select count(*) as lignes,
               count(*) filter (where valeur_fonciere is null) as sans_prix,
               count(*) filter (where coalesce(surface_reelle_bati, 0) = 0) as sans_surface,
               count(*) filter (where latitude is null) as sans_position_gps,
               count(*) filter (where adresse_numero is null) as sans_numero_de_rue
        from dvf where type_local in ('Maison', 'Appartement')
    """)
    afficher(con, "Période couverte", """
        select min(date_mutation) as premiere_vente, max(date_mutation) as derniere_vente from dvf
    """)


def qualite_dpe(con: duckdb.DuckDBPyConnection) -> None:
    print("\n##########  DPE : les diagnostics  ##########")
    afficher(con, "Lignes et numéros de DPE distincts", """
        select count(*) as lignes, count(distinct numero_dpe) as dpe_distincts from dpe
    """)
    afficher(con, "Répartition des étiquettes", """
        select etiquette_dpe, count(*) as dpe,
               round(100.0 * count(*) / sum(count(*)) over (), 1) as pourcentage
        from dpe group by 1 order by 1
    """)
    afficher(con, "Type de bâtiment", """
        select type_batiment, count(*) as dpe from dpe group by 1 order by 2 desc
    """)
    afficher(con, "Valeurs manquantes", """
        select count(*) filter (where etiquette_dpe is null) as sans_etiquette,
               count(*) filter (where surface_habitable_logement is null) as sans_surface,
               count(*) filter (where coordonnee_cartographique_x_ban is null) as sans_coordonnees,
               count(*) filter (where numero_voie_ban is null) as sans_numero_de_rue,
               count(*) filter (where numero_dpe_remplace is not null) as remplacent_un_ancien_dpe
        from dpe
    """)
    afficher(con, "Qualité du géocodage (score_ban, de 0 à 1)", """
        select case when score_ban is null then 'vide'
                    when score_ban >= 0.8 then '1) 0,8 et plus'
                    when score_ban >= 0.5 then '2) entre 0,5 et 0,8'
                    else '3) moins de 0,5' end as score,
               count(*) as dpe
        from dpe group by 1 order by 1
    """)
    afficher(con, "Période couverte", """
        select min(date_etablissement_dpe) as premier_dpe, max(date_etablissement_dpe) as dernier_dpe
        from dpe
    """)


def main() -> None:
    preparer_console()
    parser = argparse.ArgumentParser(description="Contrôle qualité DVF + DPE")
    parser.add_argument("--departement", default="44")
    parser.add_argument("--annee", type=int, default=2024)
    args = parser.parse_args()

    con = duckdb.connect()  # base en mémoire : rien n'est écrit sur le disque
    charger_dvf(con, chemin_dvf(args.departement, args.annee))
    charger_dpe(con, chemin_dpe(args.departement))
    qualite_dvf(con)
    qualite_dpe(con)


if __name__ == "__main__":
    main()
