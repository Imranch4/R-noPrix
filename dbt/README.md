# Projet dbt Réno-Prix

Les transformations SQL, en trois couches :

| Dossier | Rôle |
|---|---|
| `models/staging/` | lire les fichiers bruts, renommer, mettre les bons types |
| `models/intermediate/` | une ligne par vente, liaison vente ↔ DPE |
| `models/marts/` | résultats par commune (aucune adresse) |

## Lancer dbt

Depuis le dossier du projet, dans le terminal de VS Code :

```
cd dbt
..\.venv\Scripts\dbt.exe debug
..\.venv\Scripts\dbt.exe build
cd ..
```

- `dbt debug` vérifie que dbt trouve sa configuration et la base DuckDB.
- `dbt build` exécute tous les modèles **et** leurs tests, dans l'ordre.

Les données brutes doivent d'abord être téléchargées avec
`src/telecharger_donnees.py`. La base créée est `data/reno_prix.duckdb`.
