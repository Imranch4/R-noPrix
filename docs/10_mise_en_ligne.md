# Étape 10 : la mise en ligne

**Démo :** https://reno-prix.streamlit.app/ (mise en ligne le 23/12/2026, vérifiée : 134 communes affichées, aucune erreur)

## L'hébergeur choisi : Streamlit Community Cloud

| Critère | Ce que dit la documentation officielle (lue le 23/12/2026) |
|---|---|
| Prix | gratuit : « an open and free platform for the community » |
| Ce qu'il faut | un dépôt GitHub ; une application publique demande un dépôt public |
| Où tournent les applications | aux États-Unis (non modifiable) |
| Applications privées | une seule à la fois, visible seulement par les personnes invitées |
| Moteurs de recherche | toute application **publique** est indexée par Google et Bing ; pas de réglage pour l'empêcher |

Ce que je n'ai **pas** trouvé dans la documentation officielle : la mémoire
disponible et la mise en veille des applications peu visitées. D'autres sites
parlent d'une mise en veille après quelques heures sans visite ; dans ce cas,
un bouton permet de relancer l'application (attendre environ une minute).

L'application n'utilise que deux petits fichiers déjà dans le dépôt
(`app/donnees/resultats_commune.csv`, 16 Ko, et `infos.json`). Les données
brutes, la base DuckDB et dbt ne sont **pas** en ligne.

## La règle DVF sur les moteurs de recherche

La page officielle du jeu DVF sur data.gouv.fr dit :

> « L'article R112 A-3 du Livre des procédures fiscales prévoit que l'utilisation
> de ces fichiers ne doit pas permettre la ré-identification des personnes
> concernées, de manière indirecte. »
>
> « La réutilisation des données ne doit pas permettre l'indexation des données
> depuis les moteurs de recherche externes. »

Or une application publique sur Streamlit Community Cloud est indexée, et le
dépôt GitHub public aussi. Voici pourquoi le projet publie quand même :

- **Aucune donnée DVF n'est publiée telle quelle.** Ni vente, ni adresse, ni
  parcelle, ni numéro de vente, ni prix individuel. Seulement, par commune et
  type de bien, des **médianes** (le prix du milieu) et des nombres de ventes.
- **Chaque médiane repose sur au moins 10 ventes de chaque côté.** On ne peut
  pas retrouver le prix d'une vente précise à partir d'une médiane de 10 ventes
  ou plus. Un test automatique le vérifie à chaque envoi
  ([tests/test_vie_privee.py](../tests/test_vie_privee.py)).
- **Les colonnes publiées sont fixées par une liste blanche** dans
  [src/exporter_resultats.py](../src/exporter_resultats.py), elle aussi vérifiée
  par un test.

**Limite honnête :** c'est mon interprétation, pas un avis juridique. Je n'ai
pas pu lire le texte même de l'article R112 A-3 (Légifrance bloque la lecture
automatique) ; la page data.gouv.fr ne dit pas si la règle vise aussi les
statistiques agrégées. En cas de doute signalé par la DGFiP, il suffit de
rendre l'application privée (un clic) ou de l'arrêter.

## Ce qui a été vérifié avant de rendre le dépôt public

Rendre un dépôt public rend visible **tout son historique**, pas seulement les
fichiers d'aujourd'hui. Vérifié sur les 22 commits :

- une seule adresse e-mail d'auteur : l'adresse anonyme fournie par GitHub ;
- aucun fichier de données brutes, aucune base DuckDB, aucun fichier `.env` ;
- plus gros fichier : la capture d'écran (600 Ko) ;
- aucun mot de passe ni clé.
- un vrai numéro de vente DVF servait d'exemple dans une description dbt. Il est
  remplacé par un format neutre (`AAAA-nnnnnn`). Il reste dans les anciens
  commits : il ne renvoie qu'à une vente déjà publiée par l'État dans DVF, et ne
  contient aucun nom.

## Refaire la mise en ligne

1. Aller sur [share.streamlit.io](https://share.streamlit.io) et se connecter avec GitHub.
2. **Create app** → **Yup, I have an app**.
3. Repository `Imranch4/R-noPrix`, Branch `main`, Main file path `app/app.py`.
4. **Advanced settings** → Python version **3.13** → **Save**.
5. **Deploy**. L'installation prend quelques minutes.

Ensuite, chaque `git push` sur `main` met la démo à jour toute seule.
