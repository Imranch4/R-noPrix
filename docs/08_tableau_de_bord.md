# Étape 8 : le tableau de bord

![Tableau de bord Réno-Prix, vue Rhône et appartements](images/tableau_de_bord.png)

## Ce qu'il affiche

| Zone | Contenu |
|---|---|
| Avertissement | « Un écart de prix ne prouve pas que la rénovation en est la cause », toujours visible en haut |
| Filtres | département, type de bien, nombre minimum de ventes de chaque côté (jamais moins de 10), masquer les écarts incertains |
| Chiffres clés | communes affichées, nombre d'écarts nets, écart médian |
| Carte | un point par commune. Couleur = écart (rouge : F/G moins chers ; gris : pas d'écart ; bleu : F/G plus chers). Taille = nombre de ventes. Infobulle au survol |
| Fourchettes | les 20 plus grands écarts : point = écart, trait = fourchette à 95 % |
| Tableau | tous les résultats filtrés, avec le nombre de ventes de chaque groupe |
| Sources | DVF, DPE, geo.api.gouv.fr, licences, période et date des données |

## D'où viennent les chiffres

L'application lit **uniquement** `app/donnees/resultats_commune.csv` (16 Ko,
134 lignes). Ce fichier est créé par `src/exporter_resultats.py` à partir de la
table dbt `mart_resultats_commune`, avec une **liste blanche** de colonnes :
aucune adresse ni vente individuelle ne peut s'y trouver.

## Lancer le tableau de bord

```
cd dbt
..\.venv\Scripts\dbt.exe build
cd ..
.venv\Scripts\python.exe src\exporter_resultats.py
.venv\Scripts\streamlit.exe run app\app.py
```

Le navigateur s'ouvre sur `http://localhost:8501`. Pour arrêter, appuie sur
`Ctrl + C` dans le terminal.

## Choix de présentation

- **Échelle de couleurs divergente** (rouge ↔ gris ↔ bleu) : le gris neutre veut
  dire « pas d'écart ». La couleur cesse de foncer au-delà de ±40 %.
- **Thème clair imposé** (`.streamlit/config.toml`) : les couleurs sont choisies
  pour un fond blanc.
- **La fourchette est montrée partout** (graphique, tableau, infobulle) : un
  écart ne se lit jamais seul.

## Limites

- À Lyon, les points des 9 arrondissements se chevauchent : il faut zoomer.
- La carte de fond (CARTO, OpenStreetMap) est chargée depuis Internet.
