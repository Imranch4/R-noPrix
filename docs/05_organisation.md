# Étape 5 : l'organisation

## 1. Comment le travail est suivi

Chaque tâche du projet est une **issue** GitHub : une fiche avec un titre, une
description et un état (ouverte ou fermée). Toutes les issues sont rangées dans
un tableau **GitHub Projects** nommé « Réno-Prix », avec trois colonnes :

| Colonne | Sens |
|---|---|
| **Todo** | à faire |
| **In Progress** | en cours (une seule tâche à la fois, idéalement) |
| **Done** | terminé |

Chaque issue porte une **étiquette** (label) qui indique son étape, par exemple
`étape 6 - Données`.

## 2. La liste des tâches

La liste complète est dans [outils/taches.py](../outils/taches.py) : 29 tâches,
dont 8 terminées (étapes 0 à 5). Le script
[outils/creer_taches_github.py](../outils/creer_taches_github.py) les crée dans
GitHub. On peut le relancer sans créer de doublon.

| Étape | Tâches |
|---|---|
| 0 à 5 | préparation, besoin, faisabilité (3 tâches), cahier des charges, architecture, organisation : **faites** |
| 6. Données | télécharger 2022-2025, créer le projet dbt, modèles staging, ventes, liaison, écarts par commune, position des communes, puis extension au 59 et au 69 |
| 7. Analyse | nombre de communes classées, analyse des écarts, fourchette d'incertitude |
| 8. Tableau de bord | application avec filtres et tableau, carte, avertissement et sources |
| 9. Tests | tests dbt, tests Python sur un mini jeu de données, GitHub Actions |
| 10. Mise en ligne | vérifier l'hébergeur et la non-indexation, publier la démo |
| 11. Documentation | README final |
| 12. Candidature | CV, post LinkedIn, questions d'entretien |

## 3. Les habitudes de travail

- **Avant de commencer une tâche**, on la passe dans **In Progress**.
- **Un commit = un petit changement** qui fonctionne.
- **Fermer une tâche depuis un commit** : si le message du commit contient
  `Closes #12`, GitHub ferme automatiquement l'issue n° 12 au moment du
  `git push` (le numéro est affiché sur chaque issue).
- **Une tâche est terminée** quand le code fonctionne, que le commit est
  poussé et que les critères du cahier des charges qui la concernent sont
  vérifiés.

## 4. Recréer les tâches (si besoin)

```
winget install --id GitHub.cli
gh auth login --hostname github.com --git-protocol https --web --scopes project
.venv\Scripts\python.exe outils\creer_taches_github.py --simulation
.venv\Scripts\python.exe outils\creer_taches_github.py
```

La connexion `gh auth login` se fait dans le navigateur. Aucun mot de passe
n'est tapé dans le terminal ni enregistré dans le projet.

⚠️ Le script est lent : attends le message « Terminé ». Ne le lance jamais deux
fois en même temps, sinon il crée des doublons. C'est arrivé lors de la
première création : 18 doublons ont été fermés avec le commentaire « Doublon
de #… » et retirés du tableau.

Si `gh` n'est « pas reconnu » juste après l'installation, recharge le PATH du
terminal (ou redémarre VS Code) :

```
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
```
