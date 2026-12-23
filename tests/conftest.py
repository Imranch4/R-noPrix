"""
Préparation commune des tests (pytest lit ce fichier automatiquement).

La fixture `chaine_test` fabrique le mini jeu de données inventé, lance toute la
chaîne dbt dessus dans un dossier temporaire, puis exporte les résultats.
Elle ne tourne qu'une fois pour tous les tests (scope="session").
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "tests"))

import donnees_test  # noqa: E402  (importé après la mise à jour de sys.path)
from exporter_resultats import exporter  # noqa: E402


def _commande_dbt() -> str:
    """Trouve dbt à côté du Python utilisé (environnement virtuel), sinon dans le PATH."""
    dossier = Path(sys.executable).parent
    for nom in ("dbt.exe", "dbt"):
        if (dossier / nom).exists():
            return str(dossier / nom)
    trouve = shutil.which("dbt")
    if trouve is None:
        raise RuntimeError("dbt introuvable : installe les dépendances (pip install -r requirements.txt)")
    return trouve


@pytest.fixture(scope="session")
def chaine_test(tmp_path_factory):
    dossier = tmp_path_factory.mktemp("reno_prix_test")
    attendu = donnees_test.creer(dossier / "raw")
    base = dossier / "test.duckdb"

    env = {**os.environ,
           "RENO_PRIX_RAW": (dossier / "raw").as_posix(),
           "RENO_PRIX_DB": base.as_posix()}
    resultat = subprocess.run(
        [_commande_dbt(), "build", "--target-path", str(dossier / "target")],
        cwd=RACINE / "dbt", env=env, capture_output=True, text=True, encoding="utf-8",
    )
    if resultat.returncode != 0:
        pytest.fail("dbt build a échoué sur le jeu de test :\n" + resultat.stdout[-4000:])

    export = dossier / "export"
    exporter(base, export)
    con = duckdb.connect(str(base), read_only=True)
    yield {"con": con, "attendu": attendu, "export": export, "sortie_dbt": resultat.stdout}
    con.close()
