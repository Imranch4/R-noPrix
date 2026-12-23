"""
Résultats par commune + fourchette d'incertitude (bootstrap).

Modèle dbt écrit en Python. Pour chaque commune et type de bien classés :
  1. on prend les ventes F/G et les ventes A à D qui ont servi au calcul ;
  2. on tire au hasard, AVEC remise, autant de ventes dans chaque groupe ;
  3. on recalcule l'écart des médianes ;
  4. on recommence nb_tirages fois (1 000).
La fourchette à 95 % va du 2,5e au 97,5e centile des écarts obtenus.

Lecture : si toute la fourchette est sous 0, les F/G sont nettement moins
chers dans cette commune ; si elle contient 0, l'écart est incertain.
Rappel : même un écart net ne prouve pas que la rénovation en est la cause.

Le tirage utilise une graine fixe : le résultat est identique à chaque exécution.
"""

import numpy as np
import pandas as pd


def model(dbt, session):
    dbt.config(materialized="table")
    nb_tirages = int(dbt.config.get("nb_tirages"))
    graine = int(dbt.config.get("graine"))

    ecarts = dbt.ref("mart_ecarts_commune").df()
    ventes = dbt.ref("int_ventes").df()[["id_mutation", "code_commune", "type_bien", "prix_m2"]]
    liaison = dbt.ref("int_liaison_vente_dpe").df()[["id_mutation", "etiquette_dpe"]]

    # Ventes reliées, avec leur groupe (mêmes règles que mart_ecarts_commune)
    reliees = ventes.merge(liaison, on="id_mutation")
    reliees["groupe"] = np.select(
        [reliees["etiquette_dpe"].isin(["F", "G"]), reliees["etiquette_dpe"].isin(["A", "B", "C", "D"])],
        ["passoires", "reference"],
        default="",
    )
    reliees = reliees[reliees["groupe"] != ""]
    prix_par_groupe = {
        cle: grp["prix_m2"].to_numpy()
        for cle, grp in reliees.groupby(["code_commune", "type_bien", "groupe"])
    }

    rng = np.random.default_rng(graine)
    ic_bas, ic_haut = [], []
    for ligne in ecarts.itertuples():
        p = prix_par_groupe[(ligne.code_commune, ligne.type_bien, "passoires")]
        r = prix_par_groupe[(ligne.code_commune, ligne.type_bien, "reference")]
        # nb_tirages échantillons d'un coup : un tableau (nb_tirages x nombre de ventes)
        med_p = np.median(rng.choice(p, size=(nb_tirages, len(p)), replace=True), axis=1)
        med_r = np.median(rng.choice(r, size=(nb_tirages, len(r)), replace=True), axis=1)
        ecarts_tires = (med_p - med_r) / med_r
        ic_bas.append(np.percentile(ecarts_tires, 2.5))
        ic_haut.append(np.percentile(ecarts_tires, 97.5))

    resultat = ecarts.copy()
    resultat["ic95_bas"] = np.round(ic_bas, 4)
    resultat["ic95_haut"] = np.round(ic_haut, 4)
    resultat["lecture"] = np.select(
        [resultat["ic95_haut"] < 0, resultat["ic95_bas"] > 0],
        ["F/G nettement moins chers", "F/G nettement plus chers"],
        default="écart incertain",
    )
    return pd.DataFrame(resultat)
