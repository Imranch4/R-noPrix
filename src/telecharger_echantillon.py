"""
Télécharge un échantillon des deux sources de données pour UN département.

- DVF géolocalisées (ventes immobilières), une année : fichier CSV compressé
  publié par Etalab sur files.data.gouv.fr.
- DPE logements existants (ADEME) : toutes les lignes du département, en ne
  gardant que les colonnes utiles, via l'API publique data.ademe.fr.

Utilisation (depuis le dossier du projet) :
    .venv\\Scripts\\python.exe src\\telecharger_echantillon.py
    .venv\\Scripts\\python.exe src\\telecharger_echantillon.py --departement 59 --annee 2024

Les fichiers vont dans data/raw/ (ignoré par Git : ils ne partent pas sur GitHub).
"""

import argparse
import csv
import time
from pathlib import Path

import requests

# Dossier racine du projet = le dossier au-dessus de src/
RACINE = Path(__file__).resolve().parent.parent
DOSSIER_RAW = RACINE / "data" / "raw"

URL_DVF = "https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/departements/{dep}.csv.gz"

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


def telecharger_dvf(dep: str, annee: int) -> Path:
    """Télécharge le fichier DVF d'une année pour un département."""
    destination = DOSSIER_RAW / "dvf" / f"dvf_{dep}_{annee}.csv.gz"
    destination.parent.mkdir(parents=True, exist_ok=True)
    url = URL_DVF.format(annee=annee, dep=dep)
    print(f"DVF : téléchargement de {url}")
    with requests.get(url, headers=ENTETES, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(destination, "wb") as f:
            for morceau in r.iter_content(chunk_size=1024 * 1024):
                f.write(morceau)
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


def telecharger_dpe(dep: str) -> Path:
    """Télécharge tous les DPE d'un département, page par page, dans un CSV."""
    destination = DOSSIER_RAW / "dpe" / f"dpe_{dep}.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    params = {
        "size": 10000,  # nombre de lignes par page (le maximum de l'API)
        "qs": f'code_departement_ban:"{dep}"',
        "select": ",".join(COLONNES_DPE),
    }
    url = URL_DPE
    total_ecrit = 0
    total_attendu = None  # donné seulement par la première page de l'API
    with open(destination, "w", newline="", encoding="utf-8") as f:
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
    print(f"DPE : enregistré dans {destination} ({destination.stat().st_size / 1e6:.1f} Mo)")
    if total_attendu is not None and total_ecrit != total_attendu:
        print(f"ATTENTION : {total_ecrit} lignes reçues mais {total_attendu} attendues")
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Télécharge un échantillon DVF + DPE")
    parser.add_argument("--departement", default="44", help="code du département (44, 59 ou 69)")
    parser.add_argument("--annee", type=int, default=2024, help="année des ventes DVF")
    args = parser.parse_args()

    telecharger_dvf(args.departement, args.annee)
    telecharger_dpe(args.departement)


if __name__ == "__main__":
    main()
