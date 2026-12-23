"""
Télécharge les données brutes d'UN département.

- DVF géolocalisées (ventes immobilières) : un fichier CSV compressé par année,
  publié sur files.data.gouv.fr.
- DPE logements existants (ADEME) : toutes les lignes du département, en ne
  gardant que les colonnes utiles, via l'API publique data.ademe.fr.
- Communes (geo.api.gouv.fr) : code, nom, centre et population de chaque
  commune et arrondissement municipal (Lyon), pour placer les résultats sur la carte.

Utilisation (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\telecharger_donnees.py
    .venv\\Scripts\\python.exe src\\telecharger_donnees.py --departement 59
    .venv\\Scripts\\python.exe src\\telecharger_donnees.py --annees 2024 --forcer

Un fichier déjà présent n'est pas re-téléchargé, sauf avec --forcer.
Les fichiers vont dans data/raw/ (ignoré par Git : ils ne partent pas sur GitHub).
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import requests

# Dossier racine du projet = le dossier au-dessus de src/
RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAW = RACINE / "data" / "raw"

URL_DVF = "https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/departements/{dep}.csv.gz"
URL_COMMUNES = "https://geo.api.gouv.fr/communes"

# La base DPE commence en juillet 2021 : les ventes de 2022 à 2025 sont les plus utiles
ANNEES_PAR_DEFAUT = [2022, 2023, 2024, 2025]

# Identifiant du jeu "DPE Logements existants (depuis juillet 2021)" sur data.ademe.fr
ID_DPE = "meg-83tjwtg8dyz4vv7h1dqe"
URL_DPE = f"https://data.ademe.fr/data-fair/api/v1/datasets/{ID_DPE}/lines"

# Colonnes DPE gardées : de quoi identifier le diagnostic, sa note, le logement
# et son adresse (l'adresse sert uniquement à relier aux ventes, jamais affichée).
COLONNES_DPE = [
    "numero_dpe",
    "numero_dpe_remplace",
    "date_etablissement_dpe",
    "etiquette_dpe",
    "type_batiment",
    "surface_habitable_logement",
    "annee_construction",
    "periode_construction",
    "identifiant_ban",
    "adresse_ban",
    "numero_voie_ban",
    "nom_rue_ban",
    "code_postal_ban",
    "code_insee_ban",
    "nom_commune_ban",
    "score_ban",
    "coordonnee_cartographique_x_ban",
    "coordonnee_cartographique_y_ban",
]

# Nom neutre envoyé aux serveurs (aucune information personnelle)
ENTETES = {"User-Agent": "reno-prix/0.1 (projet etudiant open data)"}


def deja_present(destination: Path, forcer: bool) -> bool:
    if destination.exists() and not forcer:
        print(f"Déjà présent, on saute : {destination.name} (utilise --forcer pour re-télécharger)")
        return True
    return False


def telecharger_dvf(dep: str, annee: int, forcer: bool) -> Path:
    """Télécharge le fichier DVF d'une année pour un département."""
    destination = DOSSIER_RAW / "dvf" / f"dvf_{dep}_{annee}.csv.gz"
    if deja_present(destination, forcer):
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    # On écrit d'abord dans un fichier ".partiel" : si le téléchargement est
    # coupé, on ne garde pas un fichier incomplet qui serait sauté la fois suivante.
    partiel = destination.with_name(destination.name + ".partiel")
    url = URL_DVF.format(annee=annee, dep=dep)
    print(f"DVF : téléchargement de {url}")
    with requests.get(url, headers=ENTETES, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(partiel, "wb") as f:
            for morceau in r.iter_content(chunk_size=1024 * 1024):
                f.write(morceau)
    partiel.replace(destination)
    print(f"DVF : enregistré dans {destination} ({destination.stat().st_size / 1e6:.1f} Mo)")
    return destination


def lire_page(url: str, params: dict | None, essais: int = 5) -> dict:
    """Lit une page de l'API ADEME, en réessayant si le serveur répond mal."""
    for essai in range(1, essais + 1):
        try:
            r = requests.get(url, params=params, headers=ENTETES, timeout=120)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as erreur:
            if essai == essais:
                raise
            attente = 5 * essai
            print(f"  erreur ({erreur}), nouvel essai dans {attente} s")
            time.sleep(attente)
    raise RuntimeError("impossible de lire la page")  # n'arrive jamais


def telecharger_dpe(dep: str, forcer: bool) -> Path:
    """Télécharge tous les DPE d'un département, page par page, dans un CSV."""
    destination = DOSSIER_RAW / "dpe" / f"dpe_{dep}.csv"
    if deja_present(destination, forcer):
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    partiel = destination.with_name(destination.name + ".partiel")
    params = {
        "size": 10000,  # nombre de lignes par page (le maximum de l'API)
        "qs": f'code_departement_ban:"{dep}"',
        "select": ",".join(COLONNES_DPE),
    }
    url = URL_DPE
    total_ecrit = 0
    total_attendu = None  # donné seulement par la première page de l'API
    with open(partiel, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES_DPE, extrasaction="ignore")
        ecrivain.writeheader()
        while url:
            page = lire_page(url, params)
            if total_attendu is None:
                total_attendu = page.get("total")
            ecrivain.writerows(page["results"])
            total_ecrit += len(page["results"])
            print(f"DPE : {total_ecrit} / {total_attendu} lignes")
            # Le lien "next" contient déjà tous les paramètres de la page suivante
            url = page.get("next") if page["results"] else None
            params = None
    if total_attendu is not None and total_ecrit != total_attendu:
        raise SystemExit(f"ERREUR : {total_ecrit} lignes reçues mais {total_attendu} attendues. "
                         "Fichier non enregistré, relance le script.")
    partiel.replace(destination)
    print(f"DPE : enregistré dans {destination} ({destination.stat().st_size / 1e6:.1f} Mo)")
    return destination


def telecharger_communes(dep: str, forcer: bool) -> Path:
    """Télécharge le code, le nom, le centre et la population des communes.

    On inclut les arrondissements municipaux (Lyon : 69381 à 69389), car DVF et
    les DPE peuvent utiliser ces codes à la place du code de la commune.
    """
    destination = DOSSIER_RAW / "communes" / f"communes_{dep}.csv"
    if deja_present(destination, forcer):
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    params = {
        "codeDepartement": dep,
        "type": "commune-actuelle,arrondissement-municipal",
        "fields": "code,nom,centre,population,codeDepartement",
        "format": "json",
    }
    r = requests.get(URL_COMMUNES, params=params, headers=ENTETES, timeout=120)
    r.raise_for_status()
    communes = r.json()
    with open(destination, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["code_commune", "nom_commune", "code_departement",
                           "population", "longitude", "latitude"])
        for c in communes:
            lon, lat = c["centre"]["coordinates"]
            ecrivain.writerow([c["code"], c["nom"], c.get("codeDepartement", dep),
                               c.get("population", ""), lon, lat])
    print(f"Communes : {len(communes)} enregistrées dans {destination}")
    return destination


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Télécharge les données DVF + DPE d'un département")
    parser.add_argument("--departement", default="44", help="code du département (44, 59 ou 69)")
    parser.add_argument("--annees", type=int, nargs="+", default=ANNEES_PAR_DEFAUT,
                        help="années des ventes DVF (par défaut : 2022 2023 2024 2025)")
    parser.add_argument("--forcer", action="store_true",
                        help="re-télécharger même si le fichier existe déjà")
    args = parser.parse_args()

    for annee in args.annees:
        telecharger_dvf(args.departement, annee, args.forcer)
    telecharger_dpe(args.departement, args.forcer)
    telecharger_communes(args.departement, args.forcer)


if __name__ == "__main__":
    main()
