"""
Tests de la chaîne complète sur le mini jeu de données inventé (tests/donnees_test.py).
Chaque test vérifie une règle du cahier des charges (R1 à R7) ou un critère (A1 à A5).
"""

import pandas as pd
import pytest


def _valeur(con, requete):
    return con.sql(requete).fetchall()[0][0]


def test_dbt_build_complet(chaine_test):
    """Tous les modèles et tous les tests dbt passent sur le jeu de test."""
    assert "ERROR=0" in chaine_test["sortie_dbt"]
    assert "FAIL" not in chaine_test["sortie_dbt"].replace("FAIL=0", "")


def test_une_vente_comptee_une_seule_fois(chaine_test):
    """R1 / A1 : la vente sur 3 lignes (2 parcelles + 1 dépendance) n'apparaît qu'une fois."""
    con = chaine_test["con"]
    assert _valeur(con, "select count(*) from int_ventes where id_mutation = 'T-AFG-0'") == 1
    assert _valeur(con, "select count(*) - count(distinct id_mutation) from int_ventes") == 0
    # et son prix n'est pas additionné : 1 000 €/m² x 100 m²
    assert _valeur(con, "select prix_total from int_ventes where id_mutation = 'T-AFG-0'") == 100_000


@pytest.mark.parametrize("id_vente", ["T-X-2LOG", "T-X-COMM", "T-X-ECH", "T-X-2021", "T-X-MIN", "T-X-MAX"])
def test_ventes_exclues(chaine_test, id_vente):
    """R2 : plusieurs logements, local commercial, échange, avant 2022, prix extrêmes."""
    con = chaine_test["con"]
    assert _valeur(con, f"select count(*) from int_ventes where id_mutation = '{id_vente}'") == 0


def test_nombre_de_ventes_retenues_et_reliees(chaine_test):
    con, attendu = chaine_test["con"], chaine_test["attendu"]
    assert _valeur(con, "select count(*) from int_ventes") == attendu["nb_ventes_retenues"]
    assert _valeur(con, "select count(*) from int_liaison_vente_dpe") == attendu["nb_ventes_reliees"]


@pytest.mark.parametrize("id_vente", ["T-N-APRES", "T-N-LOIN", "T-N-SURF"])
def test_ventes_non_reliees(chaine_test, id_vente):
    """R3 : pas de liaison si le DPE est après la vente, trop loin, ou de surface trop différente."""
    con = chaine_test["con"]
    assert _valeur(con, f"select count(*) from int_liaison_vente_dpe where id_mutation = '{id_vente}'") == 0


def test_meilleur_candidat_et_dpe_remplace(chaine_test):
    """R3 : la surface la plus proche gagne ; un ancien DPE remplacé est écarté."""
    con = chaine_test["con"]
    assert _valeur(con, "select etiquette_dpe from int_liaison_vente_dpe where id_mutation = 'T-AAD-0'") == "A"
    assert _valeur(con, "select etiquette_dpe from int_liaison_vente_dpe where id_mutation = 'T-AAD-1'") == "B"
    assert _valeur(con, "select count(*) from stg_dpe where numero_dpe = 'DPE-T-AAD-1-ANCIEN'") == 0


def test_commune_sans_assez_de_ventes_non_classee(chaine_test):
    """R6 / A2 : Testville-B n'a que 5 ventes F/G, elle ne doit pas être classée."""
    con = chaine_test["con"]
    assert _valeur(con, "select count(*) from mart_resultats_commune where code_commune = '99002'") == 0
    assert _valeur(con, """select count(*) from mart_resultats_commune
                           where nb_ventes_passoires < 10 or nb_ventes_reference < 10""") == 0


def test_chiffres_calcules_a_la_main(chaine_test):
    """R4, R5, R7 : médianes et écart identiques au calcul fait à la main."""
    attendu = chaine_test["attendu"]
    df = chaine_test["con"].sql("select * from mart_resultats_commune").df()
    assert len(df) == attendu["nb_resultats"]
    ligne = df.iloc[0]
    for colonne in ["code_commune", "type_bien", "nb_ventes_passoires", "nb_ventes_reference",
                    "prix_m2_median_passoires", "prix_m2_median_reference", "ecart_pct"]:
        assert ligne[colonne] == attendu[colonne], colonne
    assert ligne["rang"] == 1
    assert ligne["ic95_bas"] <= ligne["ecart_pct"] <= ligne["ic95_haut"]
    assert ligne["lecture"] == "F/G nettement moins chers"


def test_export_identique_a_la_table_finale(chaine_test):
    """A4 : le fichier lu par le tableau de bord contient exactement les chiffres de la table finale."""
    export = pd.read_csv(chaine_test["export"] / "resultats_commune.csv", dtype={"code_commune": str})
    table = chaine_test["con"].sql("select * from mart_resultats_commune").df()
    commun = [c for c in export.columns]
    pd.testing.assert_frame_equal(
        export[commun].reset_index(drop=True),
        table[commun].astype(export[commun].dtypes.to_dict()).reset_index(drop=True),
        check_exact=False, atol=1e-9,
    )
