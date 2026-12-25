# Réno-Prix

**Dans quelles communes les logements classés F ou G (« passoires
énergétiques ») se vendent-ils nettement moins cher que les logements classés
A à D ?**

Réno-Prix aide un bailleur qui possède des logements F/G à choisir **quelles
communes étudier en premier** pour une rénovation énergétique avant la vente.
Le projet relie les ventes immobilières (DVF) aux diagnostics énergétiques (DPE)
dans le Nord (59), le Rhône (69) et la Loire-Atlantique (44), ventes 2022 à 2025.

**▶ Démo en ligne : https://reno-prix.streamlit.app/**

![Tests](https://github.com/Imranch4/R-noPrix/actions/workflows/tests.yml/badge.svg)

> ⚠️ **Un écart de prix ne prouve pas que la rénovation en est la cause.**
> Les logements F/G sont en général beaucoup plus anciens et plus petits que
> les A-D. L'écart mesuré mélange l'effet du DPE et ces autres différences.

![Vue d'ensemble du tableau de bord : carte des écarts et fourchettes](docs/images/vue_ensemble.png)

## Résultats

134 couples « commune + type de bien » ont au moins 10 ventes F/G et 10 ventes
A-D reliées à un DPE. Pour chacun : écart de prix médian au m² entre F/G et
A-D, avec une fourchette à 95 % (bootstrap, 1 000 tirages).

| Département | Type | Communes classées | Écart médian | F/G nettement moins chers | Écart incertain | F/G nettement plus chers |
|---|---|---|---|---|---|---|
| Loire-Atlantique (44) | appartement | 5 | −17,6 % | 3 | 2 | 0 |
| Loire-Atlantique (44) | maison | 28 | −12,7 % | 7 | 20 | 1 |
| Nord (59) | appartement | 12 | −13,5 % | 6 | 6 | 0 |
| Nord (59) | maison | 61 | −21,7 % | 47 | 14 | 0 |
| Rhône (69) | appartement | 20 | −11,3 % | 10 | 10 | 0 |
| Rhône (69) | maison | 8 | −2,0 % | 1 | 7 | 0 |
| **Total** | | **134** | | **74** | **59** | **1** |

- Dans les six groupes, l'écart médian est **négatif** : en général, les F/G
  se vendent moins cher au m² que les A-D de la même commune.
- C'est le plus net pour les **maisons du Nord** : 47 communes sur 61, écart
  médian −21,7 %.
- Pour les **maisons du Rhône**, on ne peut presque rien conclure : 8 communes,
  dont 7 écarts incertains.
- Les F/G sont **beaucoup plus anciens** : plus de 94 % ont été construits avant
  1975 dans chaque groupe (année médiane vers 1950, contre 1970 à 1989 pour les
  A-D). C'est la raison principale de l'avertissement ci-dessus.

Détail et top des communes : [docs/07_analyse.md](docs/07_analyse.md).

![Tableau de bord filtré sur les appartements du Rhône](docs/images/tableau_de_bord.png)

## Comment ça marche

```mermaid
flowchart LR
    DVF["DVF géolocalisées<br/>(ventes)"] --> PY["Python<br/>téléchargement"]
    DPE["DPE ADEME<br/>(diagnostics)"] --> PY
    PY --> RAW[("fichiers bruts<br/>jamais sur GitHub")]
    RAW --> STG["dbt staging<br/>nettoyer, typer"]
    STG --> INT["dbt intermediate<br/>1 ligne par vente<br/>liaison vente ↔ DPE"]
    INT --> MART["dbt marts<br/>écarts par commune<br/>+ fourchette 95 %"]
    MART --> EXP["export agrégé<br/>liste blanche de colonnes"]
    EXP --> APP["Streamlit<br/>démo en ligne"]
```

Les règles principales, toutes dans le SQL dbt :

1. **Une vente = une ligne.** Dans DVF, une vente peut occuper plusieurs lignes
   (parcelles, dépendances) et son prix est répété sur chacune : on regroupe
   par `id_mutation` et on ne compte le prix qu'une fois.
2. **Ventes comparables seulement** : un seul logement, sans local commercial,
   hors 1 % des prix au m² les plus bas et les plus hauts.
3. **Liaison vente ↔ DPE** : même commune et même type de bien, surface à
   ±10 %, DPE fait avant la vente, à **15 m au plus**. Contrôle : dans chaque
   département, au moins 80 % des ventes reliées ont le même numéro de rue que
   leur DPE (88,0 % dans le 44, 86,3 % dans le 59, 80,0 % dans le 69).
4. **Comparaison** : prix médian au m² des F/G contre celui des A-D (les E sont
   mis de côté), dans la même commune et pour le même type de bien.
5. **Au moins 10 ventes de chaque côté**, pour la fiabilité et pour la vie
   privée.

Méthode complète : [cahier des charges](docs/03_cahier_des_charges.md),
[architecture](docs/04_architecture.md), [données](docs/06_donnees.md).

## Qualité

- **31 tests dbt** sur les vraies données : unicité des ventes, valeurs
  autorisées, liens entre tables, contrôle de liaison ≥ 80 % par département,
  seuil de 10 ventes.
- **23 tests Python (pytest)** sur un **mini jeu de données inventé**, où chaque
  vente piège vérifie une règle, avec un résultat calculé à la main (−39,2 %)
  que la table finale, l'export et le tableau de bord doivent afficher.
- **GitHub Actions** relance tous ces tests à chaque `git push`.
- Les tests ont été testés : quand on casse exprès une règle, ils échouent.

Détail : [docs/09_tests.md](docs/09_tests.md).

## Vie privée et licences

- La démo n'affiche **que des résultats par commune** : aucune adresse,
  aucune vente individuelle, aucun numéro de vente. Les colonnes publiées sont
  fixées par une liste blanche, vérifiée par un test.
- Données : DVF géolocalisées (DGFiP, via data.gouv.fr) et DPE logements
  existants (ADEME), sous **Licence Ouverte 2.0** ; centres des communes :
  geo.api.gouv.fr.
- Les conditions DVF interdisent la ré-identification des personnes et
  l'indexation des données par les moteurs de recherche. La démo publie
  seulement des médianes d'au moins 10 ventes. C'est une interprétation, pas
  un avis juridique : voir [docs/10_mise_en_ligne.md](docs/10_mise_en_ligne.md).
- Code : [licence MIT](LICENSE). Elle ne couvre pas les données, qui gardent la leur.

## Limites

- **Pas de lien de cause à effet** : l'outil dit où étudier en premier, pas
  combien une rénovation rapporterait. Il faudrait comparer des logements de
  même époque et de même taille, ou suivre des logements avant et après
  travaux (piste pour une version 2).
- Environ **une vente sur cinq** seulement est reliée à un DPE (20,7 % à
  22,2 % selon le département). Ces ventes peuvent ne pas représenter tout le
  marché.
- Les fourchettes ne tiennent compte que du hasard de l'échantillon, pas des
  erreurs de liaison. Avec 134 fourchettes à 95 %, on s'attend à ce que 6 ou 7
  se trompent par simple hasard.
- Dans le Rhône, le contrôle de liaison est juste au seuil (80,0 %). Pour les
  appartements, un même numéro de rue ne prouve pas que c'est le bon logement.
- Lyon est traité par arrondissement. 3 codes de commune DVF ne sont pas dans
  la liste actuelle des communes (probablement des communes fusionnées, non
  vérifié) : leurs ventes risquent de ne pas trouver leur DPE.

## Refaire le projet

Prérequis : Python 3.13 et Git. Environ 25 minutes de téléchargement et
5 minutes de calcul.

```powershell
git clone https://github.com/Imranch4/R-noPrix.git
cd R-noPrix
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 1. Télécharger les données (un département à la fois)
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 44
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 59
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 69

# 2. Construire et tester les tables
cd dbt
..\.venv\Scripts\dbt.exe build
cd ..

# 3. Exporter les résultats et lancer le tableau de bord
.venv\Scripts\python.exe src\exporter_resultats.py
.venv\Scripts\streamlit.exe run app\app.py

# Tests (sans les vraies données)
.venv\Scripts\python.exe -m pytest tests
```

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `src/` | scripts Python : téléchargement, contrôles, analyse, export |
| `dbt/` | modèles SQL (staging, intermediate, marts), modèle Python bootstrap, tests |
| `app/` | tableau de bord Streamlit et le seul fichier de données publié (résultats par commune) |
| `tests/` | mini jeu de données inventé et tests pytest |
| `docs/` | une page par étape du projet |
| `.github/workflows/` | GitHub Actions |

**Outils :** Python, SQL, DuckDB, dbt, Streamlit (pydeck, Altair), pytest,
Git, GitHub (Projects, Actions), Streamlit Community Cloud.

## Les étapes du projet

1. [Le besoin](docs/01_besoin.md)
2. [La faisabilité](docs/02_faisabilite.md)
3. [Le cahier des charges](docs/03_cahier_des_charges.md)
4. [L'architecture](docs/04_architecture.md)
5. [L'organisation (GitHub Projects)](docs/05_organisation.md)
6. [Les données](docs/06_donnees.md)
7. [L'analyse des écarts](docs/07_analyse.md)
8. [Le tableau de bord](docs/08_tableau_de_bord.md)
9. [Les tests](docs/09_tests.md)
10. [La mise en ligne](docs/10_mise_en_ligne.md)
