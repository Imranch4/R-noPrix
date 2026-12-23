"""
Exporte les résultats par commune vers le petit fichier lu par le tableau de bord.

À lancer APRÈS "dbt build" (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\exporter_resultats.py

Seules les colonnes de la LISTE BLANCHE ci-dessous sont exportées : aucune
adresse ni aucune vente individuelle ne peut sortir, même par accident.
"""

import argparse
import json
from datetime import date
from pathlib import Path

import duckdb

from lecture import RACINE, preparer_console

BASE = RACINE / "data" / "reno_prix.duckdb"
DOSSIER_EXPORT = RACINE / "app" / "donnees"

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


def exporter(base: Path, dossier: Path) -> dict:
    """Écrit resultats_commune.csv et infos.json dans `dossier`. Renvoie les infos."""
    if not base.exists():
        raise SystemExit(f"Base introuvable : {base}. Lance d'abord dbt build (voir dbt/README.md).")
    con = duckdb.connect(str(base), read_only=True)
    resultats = con.sql(f"""
        select {", ".join(COLONNES_AUTORISEES)}
        from mart_resultats_commune
        order by code_departement, type_bien, rang
    """).df()

    dossier.mkdir(parents=True, exist_ok=True)
    fichier_resultats = dossier / "resultats_commune.csv"
    resultats.to_csv(fichier_resultats, index=False, encoding="utf-8")

    periode = con.sql("select min(date_vente), max(date_vente) from int_ventes").fetchall()[0]
    infos = {
        "date_export": date.today().isoformat(),
        "ventes_du": periode[0].isoformat(),
        "ventes_au": periode[1].isoformat(),
        "departements": sorted(resultats["code_departement"].unique().tolist()),
        "nb_resultats": len(resultats),
    }
    (dossier / "infos.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")
    con.close()
    print(f"{len(resultats)} résultats exportés dans {fichier_resultats}")
    return infos


def main() -> None:
    preparer_console()
    parser = argparse.ArgumentParser(description="Exporte les résultats pour le tableau de bord")
    parser.add_argument("--base", type=Path, default=BASE, help="base DuckDB à lire")
    parser.add_argument("--sortie", type=Path, default=DOSSIER_EXPORT, help="dossier d'export")
    args = parser.parse_args()
    infos = exporter(args.base, args.sortie)
    print(f"Informations : {infos}")


if __name__ == "__main__":
    main()
