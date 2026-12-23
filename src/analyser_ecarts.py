"""
Analyse des écarts de prix entre logements F/G et logements A à D,
à commune et type de bien comparables.

À lancer APRÈS "dbt build" (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\analyser_ecarts.py

Tous les résultats sont par commune ou par département : aucune adresse.
Un écart de prix ne prouve pas que la rénovation en est la cause.
"""

import duckdb

from lecture import RACINE, preparer_console

BASE = RACINE / "data" / "reno_prix.duckdb"


def afficher(con: duckdb.DuckDBPyConnection, titre: str, requete: str) -> None:
    print(f"\n=== {titre}")
    # to_string : affiche toutes les lignes et colonnes (DuckDB en masque sinon)
    print(con.sql(requete).df().to_string(index=False))


def main() -> None:
    preparer_console()
    if not BASE.exists():
        raise SystemExit(f"Base introuvable : {BASE}. Lance d'abord dbt build (voir dbt/README.md).")
    con = duckdb.connect(str(BASE), read_only=True)

    afficher(con, "Contrôle : chaque écart est-il dans sa fourchette ?", """
        select count(*) as resultats,
               count(*) filter (where ecart_pct between ic95_bas and ic95_haut) as ecart_dans_fourchette
        from mart_resultats_commune
    """)

    afficher(con, "1. Communes classées et lecture des écarts", """
        select code_departement, type_bien,
               count(*) as communes,
               round(100 * median(ecart_pct), 1) as ecart_median_pct,
               round(100 * min(ecart_pct), 1) as ecart_min_pct,
               round(100 * max(ecart_pct), 1) as ecart_max_pct,
               count(*) filter (where lecture = 'F/G nettement moins chers') as nettement_moins_chers,
               count(*) filter (where lecture = 'écart incertain') as incertains,
               count(*) filter (where lecture = 'F/G nettement plus chers') as nettement_plus_chers
        from mart_resultats_commune
        group by all order by 1, 2
    """)

    afficher(con, "2. Les 5 plus grands écarts (F/G moins chers) par département et type", """
        select code_departement, type_bien, rang, nom_commune,
               nb_ventes_passoires as n_fg, nb_ventes_reference as n_ad,
               prix_m2_median_passoires as med_fg, prix_m2_median_reference as med_ad,
               round(100 * ecart_pct, 1) as ecart_pct,
               round(100 * ic95_bas, 1) as ic_bas, round(100 * ic95_haut, 1) as ic_haut
        from mart_resultats_commune
        where rang <= 5
        order by 1, 2, rang
    """)

    afficher(con, "3. Les F/G ressemblent-ils aux A-D ? (ventes des communes classées)", """
        with reliees as (
            select v.code_departement, v.type_bien, v.surface_m2, d.annee_construction,
                   case when l.etiquette_dpe in ('F', 'G') then 'F/G' else 'A-D' end as groupe
            from int_liaison_vente_dpe l
            join int_ventes v using (id_mutation)
            join stg_dpe d using (numero_dpe)
            join mart_resultats_commune m
              on m.code_commune = v.code_commune and m.type_bien = v.type_bien
            where l.etiquette_dpe in ('A', 'B', 'C', 'D', 'F', 'G')
        )
        select code_departement, type_bien, groupe,
               count(*) as ventes,
               round(median(surface_m2)) as surface_mediane_m2,
               round(median(annee_construction)) as annee_construction_mediane,
               round(100.0 * count(*) filter (where annee_construction < 1975)
                     / count(annee_construction), 1) as pct_avant_1975
        from reliees
        group by all order by 1, 2, 3
    """)


if __name__ == "__main__":
    main()
