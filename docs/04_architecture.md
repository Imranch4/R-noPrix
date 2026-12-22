# Étape 4 : l'architecture

L'**architecture**, c'est le plan du projet : par où passent les données, dans
quel ordre, et quel outil fait quoi.

## 1. Le schéma

```mermaid
flowchart LR
    subgraph S["1. Sources (data.gouv.fr, ADEME)"]
        DVF["DVF géolocalisées<br/>fichiers CSV"]
        DPE["DPE logements existants<br/>API ADEME"]
    end

    subgraph I["2. Téléchargement (Python)"]
        PY["scripts src/<br/>téléchargent les fichiers bruts"]
        RAW[("data/raw/<br/>fichiers bruts<br/>jamais sur GitHub")]
    end

    subgraph T["3. Transformation (DuckDB + dbt)"]
        STG["staging<br/>nettoyer, typer"]
        INT["intermediate<br/>1 ligne par vente<br/>liaison vente ↔ DPE"]
        MART["marts<br/>écarts par commune<br/>aucune adresse"]
    end

    subgraph A["4. Restitution"]
        EXP["export agrégé<br/>par commune"]
        APP["tableau de bord<br/>Streamlit"]
        WEB(("démo en ligne<br/>gratuite"))
    end

    subgraph Q["Qualité (à chaque push)"]
        GHA["GitHub Actions<br/>dbt test + pytest"]
    end

    DVF --> PY
    DPE --> PY
    PY --> RAW --> STG --> INT --> MART --> EXP --> APP --> WEB
    GHA -. vérifie .-> T
    GHA -. vérifie .-> APP
```

> Si le schéma ne s'affiche pas dans VS Code, ouvre ce fichier sur GitHub :
> il y est dessiné automatiquement.

## 2. Le chemin des données, en 4 temps

1. **Sources** : DVF (les ventes) et DPE (les diagnostics), gratuites, sous
   Licence Ouverte 2.0.
2. **Téléchargement** : des scripts Python récupèrent les fichiers bruts et les
   rangent dans `data/raw/`. Ces fichiers restent sur ton PC et ne vont jamais
   sur GitHub.
3. **Transformation** : DuckDB lit les fichiers bruts, et dbt enchaîne les
   requêtes SQL en trois couches :
   - **staging** (préparation) : on renomme les colonnes, on met les bons types
     (dates, nombres), on ne garde que les colonnes utiles ;
   - **intermediate** (intermédiaire) : on regroupe les lignes pour avoir une
     ligne par vente, on applique les exclusions, puis on relie chaque vente à
     son DPE ;
   - **marts** (résultats) : on calcule les médianes et les écarts par commune
     et par type de bien. Cette table ne contient **aucune adresse**.
4. **Restitution** : la table de résultats est exportée dans un petit fichier
   (quelques communes × quelques colonnes). Le tableau de bord Streamlit lit
   ce fichier et l'affiche avec une carte, des filtres et un classement.

## 3. Le rôle de chaque outil

| Outil | Son rôle ici | En une phrase simple |
|---|---|---|
| **Python** | télécharger les données, lancer l'application, écrire les tests | le langage « couteau suisse » du projet |
| **SQL** | toutes les transformations (regrouper, relier, calculer les médianes) | le langage pour interroger des tableaux de données |
| **DuckDB** | stocker et calculer, dans un seul fichier `data/reno_prix.duckdb` | une base de données légère, sans serveur à installer |
| **dbt** | organiser les requêtes SQL en étapes, dans l'ordre, et les tester | le « chef d'orchestre » des requêtes SQL |
| **Streamlit** | le tableau de bord web (carte, filtres, tableau) | crée une page web interactive en Python |
| **Git** | garder l'historique de chaque changement | la « machine à remonter le temps » du code |
| **GitHub** | héberger le code en ligne et suivre les tâches (GitHub Projects) | le site où vit ton projet, visible par les recruteurs |
| **GitHub Actions** | lancer les tests automatiquement à chaque `git push` | un robot qui vérifie que rien n'est cassé |

## 4. Les dossiers du projet

```
R-noPrix/
├── src/                  scripts Python (téléchargement, contrôles)
├── dbt/                  projet dbt : les modèles SQL et leurs tests
│   └── models/
│       ├── staging/
│       ├── intermediate/
│       └── marts/
├── app/                  le tableau de bord Streamlit
├── tests/                tests Python (pytest)
├── docs/                 la documentation (ces pages)
├── .github/workflows/    les robots GitHub Actions
└── data/                 IGNORÉ PAR GIT : fichiers bruts et base DuckDB
```

Les dossiers `dbt/`, `app/`, `tests/` et `.github/` seront créés aux étapes 6
à 9.

## 5. Choix importants

- **Pourquoi DuckDB plutôt que PostgreSQL ?** Les données de trois
  départements tiennent sur un PC. DuckDB n'a besoin d'aucun serveur ni d'aucun
  mot de passe, et il lit directement les fichiers CSV.
- **Pourquoi dbt ?** Chaque étape de calcul devient un fichier SQL clair, que
  dbt exécute dans le bon ordre. dbt sait aussi tester les données (par
  exemple « chaque vente n'apparaît qu'une fois »). On utilisera
  l'adaptateur gratuit `dbt-duckdb`.
- **Où se fait la liaison vente ↔ DPE ?** Dans dbt, en SQL, avec l'extension
  gratuite `spatial` de DuckDB qui convertit les positions GPS en mètres. Le
  script `src/tester_liaison.py` de l'étape 2 sert de prototype.
- **Que montre la démo en ligne ?** Seulement le petit fichier de résultats
  **agrégés par commune**. Les fichiers bruts et la base complète restent sur
  le PC. C'est plus léger, et aucune adresse ne peut fuiter.
- **Les tests automatiques** (GitHub Actions) ne peuvent pas télécharger des
  centaines de Mo à chaque `push`. Ils tourneront donc sur un **mini jeu de
  données de test**, écrit à la main et signalé comme tel.

## 6. Points encore à vérifier

- **La position des communes sur la carte** : il faudra une source pour le
  centre ou le contour de chaque commune. On utilisera probablement l'API
  officielle `geo.api.gouv.fr`. Sa licence sera vérifiée à l'étape 6.
- **L'hébergement gratuit de la démo** (probablement Streamlit Community
  Cloud) et la façon d'empêcher l'indexation par les moteurs de recherche,
  exigée par DVF : à vérifier à l'étape 10.
- **La publication du fichier de résultats agrégés sur GitHub** : il ne
  contient que des statistiques par commune, sans adresse. Il faudra quand
  même relire les conditions d'utilisation de DVF à l'étape 10 avant de le
  publier.
