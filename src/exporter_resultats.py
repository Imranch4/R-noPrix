"""
Exporte les résultats par commune vers le petit fichier lu par le tableau de bord.

À lancer APRÈS "dbt build" (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\exporter_resultats.py

Seules les colonnes de la LISTE BLANCHE ci-dessous sont exportées : aucune
adresse ni aucune vente individuelle ne peut sortir, même par accident.
"""

import json
from datetime import date

import duckdb

from lecture import RACINE, preparer_console

BASE = RACINE / "data" / "reno_prix.duckdb"
DOSSIER_EXPORT = RACINE / "app" / "donnees"
FICHIER_RESULTATS = DOSSIER_EXPORT / "resultats_commune.csv"
FICHIER_INFOS = DOSSIER_EXPORT / "infos.json"

# Colonnes autorisées : uniquement des résultats agrégés par commune
COLONNES_AUTORISEES = [
    "code_departement",
    "code_commune",
    "nom_commune",
    "type_bien",
    "nb_ventes_passoires",
    "nb_ventes_reference",
    "prix_m2_median_passoires",
    "prix_m2_median_reference",
    "ecart_pct",
    "ic95_bas",
    "ic95_haut",
    "lecture",
    "rang",
    "population",
    "longitude",
    "latitude",
]


def main() -> None:
    preparer_console()
    if not BASE.exists():
        raise SystemExit(f"Base introuvable : {BASE}. Lance d'abord dbt build (voir dbt/README.md).")
    con = duckdb.connect(str(BASE), read_only=True)
    resultats = con.sql(f"""
        select {", ".join(COLONNES_AUTORISEES)}
        from mart_resultats_commune
        order by code_departement, type_bien, rang
    """).df()

    DOSSIER_EXPORT.mkdir(parents=True, exist_ok=True)
    resultats.to_csv(FICHIER_RESULTATS, index=False, encoding="utf-8")

    periode = con.sql("select min(date_vente), max(date_vente) from int_ventes").fetchall()[0]
    infos = {
        "date_export": date.today().isoformat(),
        "ventes_du": periode[0].isoformat(),
        "ventes_au": periode[1].isoformat(),
        "departements": sorted(resultats["code_departement"].unique().tolist()),
        "nb_resultats": len(resultats),
    }
    FICHIER_INFOS.write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"{len(resultats)} résultats exportés dans {FICHIER_RESULTATS}")
    print(f"Informations : {infos}")


if __name__ == "__main__":
    main()
