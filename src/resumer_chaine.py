"""
Résume la chaîne de données, département par département : combien de ventes
à chaque étape (l'"entonnoir"), qualité de la liaison et nombre de communes
classées. Tous les chiffres sont globaux : aucune adresse n'est affichée.

À lancer APRÈS "dbt build" (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\resumer_chaine.py
"""

import duckdb

from lecture import RACINE, preparer_console

BASE = RACINE / "data" / "reno_prix.duckdb"


def main() -> None:
    preparer_console()
    if not BASE.exists():
        raise SystemExit(f"Base introuvable : {BASE}. Lance d'abord dbt build (voir dbt/README.md).")
    con = duckdb.connect(str(BASE), read_only=True)

    print("\n=== Entonnoir des ventes, par département")
    print(con.sql("""
        with liaison as (
            select v.code_departement,
                   count(*) as ventes_reliees,
                   round(100.0 * count(*) filter (where l.numero_identique)
                         / count(*) filter (where l.numero_identique is not null), 1) as pct_numero_identique,
                   count(*) filter (where l.etiquette_dpe in ('F', 'G')) as reliees_f_g,
                   count(*) filter (where l.etiquette_dpe in ('A', 'B', 'C', 'D')) as reliees_a_d
            from int_liaison_vente_dpe l join int_ventes v using (id_mutation)
            group by 1
        ),
        ventes as (
            select code_departement, count(*) as ventes_retenues from int_ventes group by 1
        )
        select code_departement, ventes_retenues, ventes_reliees,
               round(100.0 * ventes_reliees / ventes_retenues, 1) as pct_reliees,
               pct_numero_identique, reliees_f_g, reliees_a_d
        from ventes join liaison using (code_departement)
        order by 1
    """))

    print("\n=== Couples commune + type de bien classés (au moins 10 ventes de chaque côté)")
    print(con.sql("""
        select code_departement, type_bien, count(*) as communes_classees
        from mart_ecarts_commune group by all order by 1, 2
    """))


if __name__ == "__main__":
    main()
