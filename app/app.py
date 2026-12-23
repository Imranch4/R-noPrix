"""
Tableau de bord Réno-Prix (Streamlit).

Lancer (depuis le dossier du projet) :
    .venv\\Scripts\\streamlit.exe run app\\app.py

L'application lit UNIQUEMENT app/donnees/resultats_commune.csv : des résultats
agrégés par commune, sans aucune adresse ni vente individuelle.
"""

import json
import os
from pathlib import Path

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st

# Les tests peuvent pointer vers un autre dossier avec RENO_PRIX_DONNEES
DOSSIER = Path(os.environ.get("RENO_PRIX_DONNEES", Path(__file__).resolve().parent / "donnees"))
FICHIER_RESULTATS = DOSSIER / "resultats_commune.csv"
FICHIER_INFOS = DOSSIER / "infos.json"

NOMS_DEPARTEMENTS = {"44": "Loire-Atlantique (44)", "59": "Nord (59)", "69": "Rhône (69)"}
TOUS = "Les trois départements"

# Couleurs (palette de référence de visualisation) : échelle divergente
# rouge (F/G moins chers) <-> gris neutre (pas d'écart) <-> bleu (F/G plus chers)
ROUGE = (236, 70, 71)     # #ec4647
GRIS = (239, 239, 239)    # #efefef
BLEU = (27, 100, 190)     # #1b64be
ECART_SATURE = 0.40       # au-delà de ±40 %, la couleur ne fonce plus
ENCRE = "#191919"
ENCRE_SECONDAIRE = "#666666"

AVERTISSEMENT = (
    "**Un écart de prix ne prouve pas que la rénovation en est la cause.** "
    "Les logements F/G sont en général plus anciens et plus petits que les A-D : "
    "l'écart mélange l'effet du DPE et ces autres différences. L'outil aide à choisir "
    "quelles communes étudier en premier ; il ne dit pas combien une rénovation rapporterait."
)


@st.cache_data
def charger() -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(FICHIER_RESULTATS, dtype={"code_departement": str, "code_commune": str})
    infos = json.loads(FICHIER_INFOS.read_text(encoding="utf-8"))
    return df, infos


def nom_departement(code: str) -> str:
    return NOMS_DEPARTEMENTS.get(code, f"Département {code}")


def couleur(ecart: float) -> list[int]:
    """Couleur divergente : gris à 0, rouge si négatif, bleu si positif."""
    t = max(-1.0, min(1.0, ecart / ECART_SATURE))
    pole = ROUGE if t < 0 else BLEU
    a = abs(t)
    return [round(g + (p - g) * a) for g, p in zip(GRIS, pole)] + [220]


def legende_carte() -> str:
    """Barre de couleurs en HTML, sous la carte."""
    return f"""
    <div style="font-size:0.85rem;color:{ENCRE_SECONDAIRE};margin-top:0.25rem">
      <div style="height:10px;border-radius:4px;
           background:linear-gradient(to right, rgb{ROUGE}, rgb{GRIS}, rgb{BLEU});"></div>
      <div style="display:flex;justify-content:space-between">
        <span>F/G moins chers (−40 % ou plus)</span><span>pas d'écart</span>
        <span>F/G plus chers (+40 % ou plus)</span>
      </div>
      <div>Taille du point : nombre de ventes utilisées (F/G + A-D).</div>
    </div>"""


def carte(df: pd.DataFrame) -> pdk.Deck:
    points = df.assign(
        couleur=df["ecart_pct"].apply(couleur),
        nb_ventes=df["nb_ventes_passoires"] + df["nb_ventes_reference"],
        ecart_txt=(df["ecart_pct"] * 100).map(lambda x: f"{x:+.1f} %".replace(".", ",")),
        fourchette_txt=df.apply(
            lambda r: f"{r.ic95_bas * 100:+.1f} à {r.ic95_haut * 100:+.1f} %".replace(".", ","), axis=1
        ),
    )
    points["rayon"] = points["nb_ventes"] ** 0.5 * 120  # en mètres, surface ~ nombre de ventes
    couche = pdk.Layer(
        "ScatterplotLayer",
        data=points,
        get_position=["longitude", "latitude"],
        get_fill_color="couleur",
        get_radius="rayon",
        radius_min_pixels=5,
        radius_max_pixels=26,
        stroked=True,
        get_line_color=[25, 25, 25, 90],
        line_width_min_pixels=1,
        pickable=True,
    )
    # Centre = milieu de la zone couverte (pas la moyenne : le Nord, qui a
    # beaucoup de communes, tirerait la carte vers le haut et cacherait le Rhône)
    vue = pdk.ViewState(
        latitude=(points["latitude"].min() + points["latitude"].max()) / 2,
        longitude=(points["longitude"].min() + points["longitude"].max()) / 2,
        zoom=4.9 if points["code_departement"].nunique() > 1 else 8.3,
    )
    infobulle = {
        "html": "<b>{nom_commune}</b> ({type_bien})<br/>"
                "Écart F/G vs A-D : <b>{ecart_txt}</b><br/>"
                "Fourchette 95 % : {fourchette_txt}<br/>"
                "{lecture}<br/>"
                "Ventes : {nb_ventes_passoires} F/G, {nb_ventes_reference} A-D",
        "style": {"backgroundColor": "white", "color": ENCRE, "fontSize": "13px"},
    }
    return pdk.Deck(layers=[couche], initial_view_state=vue, tooltip=infobulle, map_style="light")


def graphique_fourchettes(df: pd.DataFrame, nb_max: int = 20) -> alt.Chart:
    """Point = écart, trait = fourchette à 95 %. Une ligne par commune."""
    d = df.nsmallest(nb_max, "ecart_pct").assign(
        ecart=lambda x: x["ecart_pct"] * 100,
        bas=lambda x: x["ic95_bas"] * 100,
        haut=lambda x: x["ic95_haut"] * 100,
        libelle=lambda x: x["nom_commune"] + " (" + x["type_bien"] + ")",
    )
    ordre = d.sort_values("ecart")["libelle"].tolist()
    y = alt.Y("libelle:N", sort=ordre, title=None, axis=alt.Axis(labelLimit=260))
    infobulle = [
        alt.Tooltip("libelle:N", title="Commune"),
        alt.Tooltip("ecart:Q", title="Écart (%)", format="+.1f"),
        alt.Tooltip("bas:Q", title="Fourchette basse (%)", format="+.1f"),
        alt.Tooltip("haut:Q", title="Fourchette haute (%)", format="+.1f"),
        alt.Tooltip("nb_ventes_passoires:Q", title="Ventes F/G"),
        alt.Tooltip("nb_ventes_reference:Q", title="Ventes A-D"),
    ]
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#c2c2c2", strokeWidth=1).encode(x="x:Q")
    traits = alt.Chart(d).mark_rule(color=ENCRE_SECONDAIRE, strokeWidth=2).encode(
        x=alt.X("bas:Q", title="Écart de prix au m² des F/G par rapport aux A-D (%)"),
        x2="haut:Q", y=y, tooltip=infobulle,
    )
    points = alt.Chart(d).mark_circle(size=90, color=ENCRE, opacity=1).encode(
        x="ecart:Q", y=y, tooltip=infobulle,
    )
    return (zero + traits + points).properties(height=max(200, 26 * len(d)))


def tableau(df: pd.DataFrame) -> None:
    affiche = df.assign(
        departement=df["code_departement"].map(nom_departement),
        ecart=df["ecart_pct"] * 100,
        # même écriture que la colonne "Écart" (point décimal) pour un tableau cohérent
        fourchette=df.apply(lambda r: f"{r.ic95_bas * 100:+.1f} à {r.ic95_haut * 100:+.1f}", axis=1),
    ).sort_values(["departement", "type_bien", "rang"])
    colonnes = ["rang", "nom_commune", "departement", "type_bien", "nb_ventes_passoires",
                "nb_ventes_reference", "prix_m2_median_passoires", "prix_m2_median_reference",
                "ecart", "fourchette", "lecture"]
    if affiche["code_departement"].nunique() == 1:
        colonnes.remove("departement")  # inutile quand un seul département est affiché
    affiche = affiche[colonnes]
    st.dataframe(
        affiche,
        hide_index=True,
        width="stretch",
        column_config={
            "rang": st.column_config.NumberColumn("Rang", help="1 = F/G les moins chers par rapport aux A-D"),
            "nom_commune": st.column_config.TextColumn("Commune", width="medium"),
            "departement": "Département",
            "type_bien": "Type",
            "nb_ventes_passoires": st.column_config.NumberColumn("Ventes F/G"),
            "nb_ventes_reference": st.column_config.NumberColumn("Ventes A-D"),
            "prix_m2_median_passoires": st.column_config.NumberColumn("Médiane F/G (€/m²)", format="%.0f"),
            "prix_m2_median_reference": st.column_config.NumberColumn("Médiane A-D (€/m²)", format="%.0f"),
            "ecart": st.column_config.NumberColumn("Écart (%)", format="%+.1f"),
            "fourchette": st.column_config.TextColumn("Fourchette 95 % (%)"),
            "lecture": st.column_config.TextColumn("Lecture", width="medium"),
        },
    )


def main() -> None:
    st.set_page_config(page_title="Réno-Prix", layout="wide")
    df, infos = charger()

    st.title("Réno-Prix")
    st.markdown(
        "Dans quelles communes les logements classés **F ou G** se vendent-ils nettement "
        "moins cher au m² que les logements classés **A à D** ? Résultats par commune et "
        "type de bien, à partir des ventes et des diagnostics énergétiques publics."
    )
    st.warning(AVERTISSEMENT, icon="⚠️")

    # --- Filtres, sur une ligne au-dessus des résultats ---
    f1, f2, f3, f4 = st.columns([1.3, 1, 1.2, 1.2])
    noms = {nom_departement(d): d for d in infos["departements"]}
    choix_dep = f1.selectbox("Département", [TOUS] + list(noms))
    choix_type = f2.radio("Type de bien", ["Tous", "Maison", "Appartement"], horizontal=True)
    n_max = int(min(df["nb_ventes_passoires"].max(), df["nb_ventes_reference"].max()))
    seuil = f3.slider("Ventes minimum de chaque côté", min_value=10, max_value=min(n_max, 100), value=10,
                      help="Jamais moins de 10 : en dessous, le résultat n'est pas fiable.")
    nets = f4.toggle("Masquer les écarts incertains", value=False,
                     help="Un écart est incertain quand sa fourchette à 95 % contient 0.")

    vue = df[(df["nb_ventes_passoires"] >= seuil) & (df["nb_ventes_reference"] >= seuil)]
    if choix_dep != TOUS:
        vue = vue[vue["code_departement"] == noms[choix_dep]]
    if choix_type != "Tous":
        vue = vue[vue["type_bien"] == choix_type.lower()]
    if nets:
        vue = vue[vue["lecture"] != "écart incertain"]

    if vue.empty:
        st.info("Aucune commune ne correspond à ces filtres. Essaie de baisser le minimum de ventes.")
        return

    # --- Résultats clés ---
    k1, k2, k3 = st.columns(3)
    k1.metric("Communes affichées", len(vue))
    k2.metric("F/G nettement moins chers", int((vue["lecture"] == "F/G nettement moins chers").sum()))
    k3.metric("Écart médian", f"{vue['ecart_pct'].median() * 100:+.1f} %".replace(".", ","))

    # --- Carte et fourchettes ---
    g, d = st.columns([1.1, 1])
    with g:
        st.subheader("Carte des écarts")
        st.pydeck_chart(carte(vue), height=520)
        st.markdown(legende_carte(), unsafe_allow_html=True)
    with d:
        st.subheader("Les plus grands écarts, avec leur fourchette")
        st.caption("Point : écart mesuré. Trait : fourchette à 95 %. "
                   "Si le trait coupe la ligne 0, l'écart est incertain. 20 communes au plus.")
        st.altair_chart(graphique_fourchettes(vue), width="stretch")

    st.subheader("Tous les résultats")
    tableau(vue)

    # --- Sources ---
    st.divider()
    st.caption(
        f"Ventes DVF du {infos['ventes_du']} au {infos['ventes_au']}, reliées aux DPE à 15 m au plus. "
        f"Données exportées le {infos['date_export']}. "
        "Sources : DVF géolocalisées (data.gouv.fr, DGFiP) et DPE logements existants (ADEME), "
        "Licence Ouverte 2.0 ; centres des communes : geo.api.gouv.fr (INSEE, DINUM, OpenStreetMap). "
        "Résultats par commune uniquement : aucune adresse ni vente individuelle n'est affichée. "
        "Méthode, code et limites : [dépôt GitHub du projet](https://github.com/Imranch4/R-noPrix)."
    )


main()
