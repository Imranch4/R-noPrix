"""
Mini jeu de données de TEST, entièrement inventé (ce ne sont pas de vraies ventes).

Département fictif "99", communes fictives "Testville-A" (99001) et
"Testville-B" (99002). Chaque vente sert à vérifier une règle précise, et les
résultats attendus sont calculés à la main ci-dessous (dictionnaire ATTENDU).

Commune A, maisons de 100 m², vendues le 15/06/2024, DPE du 10/01/2024 :
  - 12 ventes F/G à 1 000, 1 100, ..., 2 100 €/m²  -> médiane 1 550 €/m²
  - 12 ventes A-D à 2 000, 2 100, ..., 3 100 €/m²  -> médiane 2 550 €/m²
  - écart attendu = (1 550 - 2 550) / 2 550 = -0,3922
  Parmi elles :
  - la vente F/G n° 1 occupe 2 lignes (2 parcelles) + 1 dépendance : comptée UNE fois (R1)
  - la vente A-D n° 1 a deux DPE candidats (A à la bonne surface, G à 105 m²) : on garde A
  - la vente A-D n° 2 a un ancien DPE G, plus proche (2 m), remplacé par un DPE B :
    l'ancien doit être écarté, sinon il gagnerait et les comptes changeraient
Ventes qui ne doivent PAS compter (elles ont toutes un DPE F tout proche) :
  - 2 logements dans la même vente ; un logement + un local commercial ;
    nature "Echange" ; vente de 2021 (avant 2022)          -> exclues de int_ventes (R2)
  - prix extrêmes 10 €/m² et 50 000 €/m²                   -> exclues (1 % extrêmes)
  - DPE fait APRÈS la vente ; DPE à 100 m ; DPE de 150 m²   -> non reliées (R3)
Commune B : 5 ventes F/G et 15 A-D -> moins de 10 F/G : NON classée (R6, critère A2).
"""

import csv
import gzip
from pathlib import Path

import duckdb

DEP = "99"
COMMUNES = {
    "99001": ("Testville-A", 2.000, 47.000),
    "99002": ("Testville-B", 2.300, 47.000),
}

ATTENDU = {
    "nb_resultats": 1,
    "code_commune": "99001",
    "type_bien": "maison",
    "nb_ventes_passoires": 12,
    "nb_ventes_reference": 12,
    "prix_m2_median_passoires": 1550.0,
    "prix_m2_median_reference": 2550.0,
    "ecart_pct": round((1550 - 2550) / 2550, 4),  # -0.3922
    # ventes retenues dans int_ventes : 24 (A) + 3 (A, non reliées) + 20 (B)
    "nb_ventes_retenues": 47,
    "nb_ventes_reliees": 44,
}

COLONNES_DVF = [
    "id_mutation", "date_mutation", "nature_mutation", "valeur_fonciere", "adresse_numero",
    "code_commune", "nom_commune", "code_departement", "id_parcelle", "lot1_numero",
    "type_local", "surface_reelle_bati", "nombre_pieces_principales", "longitude", "latitude",
]
COLONNES_DPE = [
    "numero_dpe", "numero_dpe_remplace", "date_etablissement_dpe", "etiquette_dpe",
    "type_batiment", "surface_habitable_logement", "annee_construction", "periode_construction",
    "code_insee_ban", "nom_commune_ban", "numero_voie_ban", "score_ban",
    "coordonnee_cartographique_x_ban", "coordonnee_cartographique_y_ban",
]


def _vers_lambert93(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Convertit des positions GPS (longitude, latitude) en Lambert 93 (mètres)."""
    con = duckdb.connect()
    con.execute("INSTALL spatial")
    con.execute("LOAD spatial")
    con.execute("SET geometry_always_xy = true")
    resultat = []
    for lon, lat in points:
        x, y = con.execute(
            "select st_x(p), st_y(p) from (select st_transform(st_point(?, ?), 'EPSG:4326', 'EPSG:2154') p)",
            [lon, lat],
        ).fetchall()[0]
        resultat.append((x, y))
    con.close()
    return resultat


def creer(dossier: Path) -> dict:
    """Écrit les fichiers bruts de test dans `dossier` (même forme que data/raw)."""
    ventes = []   # (id, commune, prix_m2, etiquette, cas) : une vente "normale" chacune
    for i in range(12):
        ventes.append((f"T-AFG-{i}", "99001", 1000 + 100 * i, "F" if i % 2 else "G", "normal"))
    for i in range(12):
        ventes.append((f"T-AAD-{i}", "99001", 2000 + 100 * i, "ABCD"[i % 4], "normal"))
    for i in range(5):
        ventes.append((f"T-BFG-{i}", "99002", 1200 + 100 * i, "F", "normal"))
    for i in range(15):
        ventes.append((f"T-BAD-{i}", "99002", 2200 + 100 * i, "C", "normal"))
    ventes += [
        ("T-X-2LOG", "99001", 1500, "F", "deux_logements"),
        ("T-X-COMM", "99001", 1500, "F", "local_commercial"),
        ("T-X-ECH", "99001", 1500, "F", "echange"),
        ("T-X-2021", "99001", 1500, "F", "annee_2021"),
        ("T-X-MIN", "99001", 10, "F", "normal"),          # prix extrême bas
        ("T-X-MAX", "99001", 50000, "F", "normal"),       # prix extrême haut
        ("T-N-APRES", "99001", 1500, "F", "dpe_apres"),
        ("T-N-LOIN", "99001", 1500, "F", "dpe_loin"),
        ("T-N-SURF", "99001", 1500, "F", "dpe_surface"),
    ]

    # une position par vente, espacées d'environ 230 m pour qu'aucun DPE ne touche une autre vente
    positions = []
    for k, (_, commune, *_rest) in enumerate(ventes):
        _, lon0, lat0 = COMMUNES[commune]
        positions.append((lon0 + 0.003 * (k % 10), lat0 + 0.003 * (k // 10)))
    lambert = _vers_lambert93(positions)

    lignes_dvf, lignes_dpe = [], []
    for k, (id_vente, commune, prix_m2, etiquette, cas) in enumerate(ventes):
        nom = COMMUNES[commune][0]
        lon, lat = positions[k]
        x, y = lambert[k]
        surface = 100
        base = {
            "id_mutation": id_vente, "date_mutation": "2024-06-15", "nature_mutation": "Vente",
            "valeur_fonciere": prix_m2 * surface, "adresse_numero": str(k + 1),
            "code_commune": commune, "nom_commune": nom, "code_departement": DEP,
            "id_parcelle": f"{commune}000AB{k:04d}", "lot1_numero": "",
            "type_local": "Maison", "surface_reelle_bati": surface,
            "nombre_pieces_principales": 4, "longitude": lon, "latitude": lat,
        }
        if cas == "echange":
            base["nature_mutation"] = "Echange"
        if cas == "annee_2021":
            base["date_mutation"] = "2021-06-15"
        lignes_dvf.append(base)

        if id_vente == "T-AFG-0":  # même maison sur une 2e parcelle + une dépendance
            lignes_dvf.append({**base, "id_parcelle": f"{commune}000AB9999"})
            lignes_dvf.append({**base, "type_local": "Dépendance", "surface_reelle_bati": ""})
        if cas == "deux_logements":
            lignes_dvf.append({**base, "surface_reelle_bati": 60})
        if cas == "local_commercial":
            lignes_dvf.append({**base, "type_local": "Local industriel. commercial ou assimilé",
                               "surface_reelle_bati": 40})

        dpe = {
            "numero_dpe": f"DPE-{id_vente}", "numero_dpe_remplace": "",
            "date_etablissement_dpe": "2024-01-10", "etiquette_dpe": etiquette,
            "type_batiment": "maison", "surface_habitable_logement": surface,
            "annee_construction": 1950 if etiquette in "FG" else 1990, "periode_construction": "",
            "code_insee_ban": commune, "nom_commune_ban": nom, "numero_voie_ban": str(k + 1),
            "score_ban": 0.9,
            "coordonnee_cartographique_x_ban": round(x + 5, 2),   # à 5 m de la vente
            "coordonnee_cartographique_y_ban": round(y, 2),
        }
        if cas == "dpe_apres":
            dpe["date_etablissement_dpe"] = "2024-09-01"
        if cas == "dpe_loin":
            dpe["coordonnee_cartographique_x_ban"] = round(x + 100, 2)
        if cas == "dpe_surface":
            dpe["surface_habitable_logement"] = 150
        lignes_dpe.append(dpe)

        if id_vente == "T-AAD-0":  # 2e candidat : G, surface moins proche -> ne doit pas gagner
            lignes_dpe.append({**dpe, "numero_dpe": "DPE-T-AAD-0-BIS", "etiquette_dpe": "G",
                               "surface_habitable_logement": 105})
        if id_vente == "T-AAD-1":  # ancien DPE G remplacé par le DPE de la vente
            lignes_dpe.append({**dpe, "numero_dpe": "DPE-T-AAD-1-ANCIEN", "etiquette_dpe": "G",
                               "coordonnee_cartographique_x_ban": round(x + 2, 2)})
            lignes_dpe[-2]["numero_dpe_remplace"] = "DPE-T-AAD-1-ANCIEN"

    (dossier / "dvf").mkdir(parents=True, exist_ok=True)
    (dossier / "dpe").mkdir(parents=True, exist_ok=True)
    (dossier / "communes").mkdir(parents=True, exist_ok=True)

    with gzip.open(dossier / "dvf" / f"dvf_{DEP}_2024.csv.gz", "wt", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES_DVF)
        ecrivain.writeheader()
        ecrivain.writerows(lignes_dvf)
    with open(dossier / "dpe" / f"dpe_{DEP}.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES_DPE)
        ecrivain.writeheader()
        ecrivain.writerows(lignes_dpe)
    with open(dossier / "communes" / f"communes_{DEP}.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["code_commune", "nom_commune", "code_departement", "population",
                           "longitude", "latitude"])
        for code, (nom, lon, lat) in COMMUNES.items():
            ecrivain.writerow([code, nom, DEP, 1000, lon, lat])
    return ATTENDU
