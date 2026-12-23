# Étape 6 : les données

Chaîne complète, des fichiers bruts à la table de résultats par commune, pour
**Loire-Atlantique (44), Nord (59) et Rhône (69)**, ventes **2022 à 2025**.
Tous les chiffres viennent de `src/resumer_chaine.py`, lancé le 23 décembre 2026
après `dbt build`.

## 1. Les données téléchargées

| Département | Lignes DVF | Ventes DVF | DPE | Communes et arrondissements |
|---|---|---|---|---|
| 44 | 334 601 | 133 540 | 361 715 | 207 |
| 59 | 424 376 | 176 169 | 622 001 | 647 |
| 69 | 354 101 | 134 818 | 526 620 | 275 |

Sources : DVF géolocalisées (data.gouv.fr) et DPE logements existants (ADEME),
toutes deux sous Licence Ouverte 2.0. Communes : geo.api.gouv.fr (INSEE,
DINUM, OpenStreetMap). Pour ces communes, seuls le **centre** et la population
sont utilisés : la licence exacte des contours n'est pas précisée sur le site
officiel.

## 2. Les modèles dbt

| Couche | Modèle | Rôle |
|---|---|---|
| staging | `stg_dvf_lignes` | lignes DVF typées, sans nom de rue |
| staging | `stg_dpe` | DPE typés, sans nom de rue, sans les anciens DPE remplacés |
| staging | `stg_communes` | code, nom, centre et population des communes |
| intermediate | `int_ventes` | **une ligne par vente** (règles R1, R2) |
| intermediate | `int_liaison_vente_dpe` | le DPE retenu pour chaque vente (règle R3) |
| marts | `mart_ecarts_commune` | écarts de prix par commune et type de bien (R4 à R7) |

**26 tests** passent avec `dbt build`. En voici quelques-uns : chaque vente
n'apparaît qu'une fois (A1), aucune commune classée n'a moins de 10 ventes
dans un groupe (A2), le contrôle de liaison atteint 80 % **dans chaque
département** (A5).

## 3. L'entonnoir des ventes

| | 44 | 59 | 69 |
|---|---|---|---|
| Ventes DVF (tous types) | 133 540 | 176 169 | 134 818 |
| Ventes retenues (`int_ventes`) | 77 640 | 116 684 | 82 554 |
| Ventes reliées à un DPE | 16 079 (20,7 %) | 25 859 (22,2 %) | 18 209 (22,1 %) |
| Contrôle : numéro de rue identique | 88,0 % | 86,3 % | 80,0 % |
| Reliées à un DPE F ou G | 1 612 | 3 120 | 1 717 |
| Reliées à un DPE A à D | 11 897 | 16 399 | 13 213 |

**Ventes retenues** : ventes classiques d'un seul logement, sans local
commercial, avec prix, surface et position, hors 1 % de prix au m² extrêmes.

## 4. Les communes classées

Couples « commune + type de bien » avec **au moins 10 ventes F/G et 10 ventes
A à D** :

| | Maisons | Appartements |
|---|---|---|
| 44 | 28 | 5 |
| 59 | 61 | 12 |
| 69 | 8 | 20 |
| **Total** | **97** | **37** |

## 5. Les choix faits pendant cette étape

- **Distance de liaison ramenée de 20 m à 15 m.** À 20 m, le contrôle tombait
  à 76,3 % dans le Rhône, sous l'objectif de 80 %. La tranche 15 à 20 m était la
  moins fiable dans les trois départements. Prix à payer : moins de ventes
  reliées, et 134 couples classés au lieu de 210.
- **Le test du critère A5 vérifie chaque département.** L'ancienne version
  calculait un taux global d'environ 81 %, qui cachait le Rhône.
- **Ventes avec un local commercial exclues** : leur prix mélange logement et
  commerce.
- **Arrondissements de Lyon** : DVF et les DPE utilisent tous les deux les
  codes 69381 à 69389. La liaison se fait donc par arrondissement.
- **Vie privée** : la table finale ne contient que des communes avec au moins
  10 ventes par groupe. Une « médiane » de 1 ou 2 ventes serait le prix d'une
  vente précise.

## 6. Limites connues

- Seulement **une vente sur cinq environ** est reliée à un DPE. Les ventes non
  reliées peuvent être différentes des autres : les résultats décrivent les
  ventes reliées, pas tout le marché.
- Le Rhône est **juste au seuil** de 80 % de numéros identiques.
- Pour les appartements, un numéro de rue identique ne prouve pas que c'est le
  bon logement : deux appartements du même immeuble ont le même numéro.
- Certaines ventes avaient plusieurs DPE candidats aux étiquettes différentes.
  On a gardé celui dont la surface est la plus proche, ce qui reste incertain.
- 3 codes de commune DVF (69152, 69159, 59070) ne sont pas dans la liste
  actuelle des communes : ce sont probablement d'anciennes communes fusionnées
  (non vérifié). Leurs ventes risquent de ne pas trouver leur DPE.
- 61 DPE du Rhône portent le code de Lyon sans arrondissement (69123) : ils ne
  peuvent pas être reliés.

## 7. Tout refaire

```
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 44
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 59
.venv\Scripts\python.exe src\telecharger_donnees.py --departement 69
cd dbt
..\.venv\Scripts\dbt.exe build
cd ..
.venv\Scripts\python.exe src\resumer_chaine.py
```

Durée sur le PC de développement : environ 25 minutes pour les
téléchargements et 5 minutes pour `dbt build`.
