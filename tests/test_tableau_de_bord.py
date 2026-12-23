"""
Tests du tableau de bord Streamlit, sans navigateur (outil AppTest de Streamlit).
Critères A4 (chiffres affichés exacts) et A6 (avertissement visible).
"""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app" / "app.py")


@pytest.fixture
def app_sur_jeu_de_test(chaine_test, monkeypatch):
    monkeypatch.setenv("RENO_PRIX_DONNEES", str(chaine_test["export"]))
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    yield at
    os.environ.pop("RENO_PRIX_DONNEES", None)


def test_aucune_erreur_et_avertissement_visible(app_sur_jeu_de_test):
    at = app_sur_jeu_de_test
    assert not at.exception
    assert any("ne prouve pas que la rénovation en est la cause" in w.value for w in at.warning)


def test_chiffres_affiches_exacts(app_sur_jeu_de_test, chaine_test):
    at = app_sur_jeu_de_test
    attendu = chaine_test["attendu"]
    valeurs = {m.label: m.value for m in at.metric}
    assert valeurs["Communes affichées"] == str(attendu["nb_resultats"])
    assert valeurs["F/G nettement moins chers"] == "1"
    ecart_txt = f"{attendu['ecart_pct'] * 100:+.1f} %".replace(".", ",")
    assert valeurs["Écart médian"] == ecart_txt   # "-39,2 %"
    tableau = at.dataframe[0].value
    assert len(tableau) == attendu["nb_resultats"]
    assert tableau.iloc[0]["prix_m2_median_passoires"] == attendu["prix_m2_median_passoires"]


def test_filtre_sans_resultat_affiche_un_message(app_sur_jeu_de_test):
    at = app_sur_jeu_de_test
    at.radio[0].set_value("Appartement").run()
    assert not at.exception
    assert any("Aucune commune" in i.value for i in at.info)


def test_couleurs_de_la_carte():
    """Gris à 0, rouge quand les F/G sont moins chers, bleu quand ils sont plus chers."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("app_module", APP)
    # on ne charge que les fonctions : l'appel main() à la fin du fichier est sans effet hors Streamlit
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.couleur(0)[:3] == list(module.GRIS)
    assert module.couleur(-1)[:3] == list(module.ROUGE)
    assert module.couleur(+1)[:3] == list(module.BLEU)
