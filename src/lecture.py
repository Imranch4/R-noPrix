"""
Fonctions communes pour lire les fichiers bruts avec DuckDB.

On les met à part pour que tous les scripts lisent les données de la même façon.
"""

import sys
from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAW = RACINE / "data" / "raw"


def preparer_console() -> None:
    """Affiche correctement les accents dans le terminal Windows."""
    sys.stdout.reconfigure(encoding="utf-8")


def chemin_dvf(dep: str, annee: int) -> Path:
    return DOSSIER_RAW / "dvf" / f"dvf_{dep}_{annee}.csv.gz"


def chemin_dpe(dep: str) -> Path:
    return DOSSIER_RAW / "dpe" / f"dpe_{dep}.csv"


def verifier_fichier(chemin: Path) -> None:
    if not chemin.exists():
        raise SystemExit(
            f"Fichier introuvable : {chemin}\n"
            "Lance d'abord : .venv\\Scripts\\python.exe src\\telecharger_echantillon.py"
        )


def charger_dvf(con: duckdb.DuckDBPyConnection, chemin: Path) -> None:
    """Crée la table `dvf` à partir du fichier CSV compressé.

    quote='"' est obligatoire : certaines adresses contiennent une virgule entre
    guillemets, et DuckDB ne le devine pas tout seul.
    Les codes (commune, parcelle...) sont lus comme du texte pour garder les zéros.
    """
    verifier_fichier(chemin)
    con.execute(f"""
        create or replace table dvf as
        select * from read_csv('{chemin.as_posix()}', header = true, quote = '"',
            types = {{
                'code_commune': 'VARCHAR', 'code_postal': 'VARCHAR',
                'code_departement': 'VARCHAR', 'id_parcelle': 'VARCHAR',
                'adresse_code_voie': 'VARCHAR', 'adresse_numero': 'VARCHAR',
                'lot1_numero': 'VARCHAR'
            }})
    """)


def charger_dpe(con: duckdb.DuckDBPyConnection, chemin: Path) -> None:
    """Crée la table `dpe` à partir du fichier CSV téléchargé depuis l'ADEME."""
    verifier_fichier(chemin)
    con.execute(f"""
        create or replace table dpe as
        select * from read_csv('{chemin.as_posix()}', header = true, quote = '"',
            types = {{
                'code_insee_ban': 'VARCHAR', 'code_postal_ban': 'VARCHAR',
                'numero_voie_ban': 'VARCHAR', 'identifiant_ban': 'VARCHAR'
            }})
    """)
