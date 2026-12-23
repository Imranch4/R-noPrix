"""
Critère A3 (et règle DVF) : aucune adresse ni vente individuelle ne sort vers le
tableau de bord. On vérifie le fichier RÉELLEMENT publié dans le dépôt, et
l'export du jeu de test.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from exporter_resultats import COLONNES_AUTORISEES

RACINE = Path(__file__).resolve().parent.parent
PUBLIE = RACINE / "app" / "donnees"
MOTS_INTERDITS = ["adresse", "rue", "voie", "numero", "parcelle", "mutation", "dpe", "lot"]


def _verifier(dossier: Path) -> pd.DataFrame:
    df = pd.read_csv(dossier / "resultats_commune.csv", dtype={"code_commune": str})
    # 1. uniquement les colonnes de la liste blanche
    assert list(df.columns) == COLONNES_AUTORISEES
    # 2. aucun nom de colonne qui ressemble à une adresse ou à un identifiant de vente
    for colonne in df.columns:
        for mot in MOTS_INTERDITS:
            assert mot not in colonne, f"colonne suspecte : {colonne}"
    # 3. jamais moins de 10 ventes par groupe (une médiane de 1 ou 2 ventes = un prix individuel)
    assert (df["nb_ventes_passoires"] >= 10).all()
    assert (df["nb_ventes_reference"] >= 10).all()
    # 4. une seule ligne par commune et type de bien
    assert not df.duplicated(["code_commune", "type_bien"]).any()
    return df


def test_fichier_publie_sans_donnees_personnelles():
    if not (PUBLIE / "resultats_commune.csv").exists():
        pytest.skip("pas encore de fichier publié")
    df = _verifier(PUBLIE)
    infos = json.loads((PUBLIE / "infos.json").read_text(encoding="utf-8"))
    assert infos["nb_resultats"] == len(df)
    assert sorted(df["code_departement"].astype(str).unique()) == infos["departements"]


def test_fichier_publie_chiffres_coherents():
    if not (PUBLIE / "resultats_commune.csv").exists():
        pytest.skip("pas encore de fichier publié")
    df = pd.read_csv(PUBLIE / "resultats_commune.csv")
    ecart = (df["prix_m2_median_passoires"] - df["prix_m2_median_reference"]) / df["prix_m2_median_reference"]
    # les médianes publiées sont arrondies à l'euro : tolérance de 0,1 point de %
    assert (abs(ecart - df["ecart_pct"]) < 0.001).all()
    assert ((df["ic95_bas"] <= df["ecart_pct"]) & (df["ecart_pct"] <= df["ic95_haut"])).all()


def test_export_du_jeu_de_test_sans_donnees_personnelles(chaine_test):
    _verifier(chaine_test["export"])
