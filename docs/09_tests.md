# Étape 9 : les tests

## Le principe

Un **test** est un petit programme qui vérifie qu'une règle est respectée et
qui crie si ce n'est plus le cas. Les tests tournent à deux endroits :

1. **Sur ton ordinateur**, quand tu tapes la commande ci-dessous.
2. **Sur GitHub (GitHub Actions)**, tout seuls, à chaque `git push`. Le
   résultat apparaît dans l'onglet **Actions** du dépôt et sur le badge du README.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt   # une seule fois
.venv\Scripts\python.exe -m pytest tests -v
```

## Le mini jeu de données inventé

Les vraies données pèsent plusieurs centaines de Mo et ne sont pas dans le
dépôt. Les tests utilisent donc un **jeu de données inventé**
([tests/donnees_test.py](../tests/donnees_test.py)) : un faux département « 99 »
avec deux fausses communes (Testville-A et Testville-B), 53 ventes (57 lignes DVF) et leurs DPE.
Aucune vraie adresse, aucune vraie personne.

Chaque vente piège y est mise **exprès** pour vérifier une règle :

| Vente piège | Ce qu'elle vérifie |
|---|---|
| Vente sur 3 lignes (2 parcelles + 1 dépendance) | comptée une seule fois, prix non additionné (R1, A1) |
| 2 logements, local commercial, échange, vente de 2021 | exclues (R2) |
| Prix au m² extrêmes (10 € et 50 000 €) | exclus (R2) |
| DPE fait après la vente, DPE à 100 m, surface trop différente | non reliées (R3) |
| Deux DPE candidats de surfaces différentes | la surface la plus proche gagne (R3) |
| Ancien DPE remplacé, placé **plus près** que le nouveau | écarté (R3) ; s'il ne l'était pas, il gagnerait et le test échouerait |
| Testville-B : 5 ventes F/G seulement | commune non classée (R6, A2) |

Les prix ont été choisis pour que le résultat se calcule **à la main** :
médiane F/G = 1 550 €/m², médiane A-D = 2 550 €/m²,
écart = (1 550 − 2 550) / 2 550 = **−39,2 %**. Les tests vérifient que la
table finale, le fichier exporté et le tableau de bord affichent exactement ces
chiffres (A4).

## Les 23 tests Python (pytest)

| Fichier | Nombre | Ce qu'il vérifie |
|---|---|---|
| [test_chaine.py](../tests/test_chaine.py) | 16 | toute la chaîne dbt sur le mini jeu : les 31 tests dbt passent, ventes comptées une fois, exclusions, liaison, seuil de 10 ventes, chiffres calculés à la main, export identique à la table finale |
| [test_vie_privee.py](../tests/test_vie_privee.py) | 3 | le fichier **réellement publié** (`app/donnees/`) et l'export de test : seulement les colonnes autorisées, aucune colonne d'adresse ou d'identifiant, toujours au moins 10 ventes par groupe, chiffres cohérents (A3) |
| [test_tableau_de_bord.py](../tests/test_tableau_de_bord.py) | 4 | le tableau de bord, sans navigateur : aucune erreur, avertissement visible (A6, vérifié à la main jusqu'ici, maintenant automatique), chiffres affichés exacts, message si aucun résultat, couleurs de la carte |

S'y ajoutent les **31 tests dbt** (écrits aux étapes précédentes : unicité,
valeurs non vides, valeurs autorisées, liens entre tables, taux de numéros
identiques ≥ 80 % par département, seuil de 10 ventes). Ils tournent sur le
mini jeu dans pytest, et sur les vraies données avec `dbt build`.

## Vérifié le 23/12/2026

- `pytest tests` : **23 passed** sur le mini jeu.
- **Test du test** : j'ai désactivé exprès l'exclusion des DPE remplacés
  dans `stg_dpe.sql`. Résultat : 3 tests échouent (dont le calcul à la main).
  Code remis à l'identique ensuite.
- `dbt build` sur les vraies données (44, 59, 69) : **PASS=38** (7 modèles +
  31 tests), aucune erreur.

## Ce qui a changé dans le code pour pouvoir tester

- dbt lit les dossiers dans des **variables d'environnement** facultatives
  (`RENO_PRIX_RAW`, `RENO_PRIX_DB`). Sans elles, rien ne change : il lit
  `data/raw` et écrit `data/reno_prix.duckdb`.
- `exporter_resultats.py` accepte `--base` et `--sortie`.
- Le tableau de bord accepte `RENO_PRIX_DONNEES` et un code de département inconnu.

## Limites

- Le mini jeu ne couvre que des cas prévus ; un cas réel imprévu peut passer
  au travers. Les tests dbt sur les vraies données restent donc nécessaires.
- Le tirage au sort de la fourchette à 95 % est vérifié seulement par
  « l'écart est dans sa fourchette », pas par une valeur exacte.
- GitHub Actions a besoin d'Internet pour installer l'extension spatiale de
  DuckDB. Le service est gratuit pour un dépôt public ; pour un dépôt privé,
  GitHub offre un quota gratuit de minutes par mois (largement suffisant ici :
  un passage dure quelques minutes).
