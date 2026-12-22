# Étape 3 : le cahier des charges de la version 1

Le **cahier des charges** dit précisément ce que l'outil doit faire, et ce
qu'il ne fera pas. Il s'appuie sur le besoin ([étape 1](01_besoin.md)) et sur
ce que les données permettent ([étape 2](02_faisabilite.md)).

Chaque exigence porte un niveau :
- **DOIT** : obligatoire, sinon la version 1 n'est pas finie ;
- **DEVRAIT** : prévu, mais on peut le reporter si on manque de temps.

## 1. Le périmètre

| Élément | Version 1 |
|---|---|
| Zone | **DOIT** : Loire-Atlantique (44). **DEVRAIT** : Nord (59) et Rhône (69), avec le même code (seul le code du département change). |
| Ventes | DVF, années **2022 à 2025**, nature « Vente », **un seul logement** par vente (maison ou appartement). |
| Diagnostics | DPE logements existants de l'ADEME (depuis juillet 2021). |
| Échelle des résultats | La **commune**, séparément pour les maisons et pour les appartements. |

## 2. Les règles de calcul

**R1. Une vente = un `id_mutation`.** Les lignes d'une même vente sont
regroupées avant tout calcul. Le prix n'est jamais additionné entre les lignes.

**R2. Ventes exclues** : celles qui ont plusieurs logements, pas de prix, pas
de surface ou pas de position. Celles dont le prix au m² est extrême sont aussi
exclues : les 1 % les plus bas et les 1 % les plus hauts du département, par
type de bien. Un prix extrême est souvent une erreur ou une vente spéciale.

**R3. Liaison vente ↔ DPE** : même commune, même type de logement, surface à
±10 %, DPE fait avant la vente, distance courte. La règle exacte (20 m, avec
ou sans « même numéro de rue ») sera choisie à l'étape 6. Objectif : au moins
**80 % de numéros de rue identiques** au contrôle.

**R4. Deux groupes comparés** dans chaque commune et chaque type de bien :
- **groupe « passoires »** : ventes reliées à un DPE **F ou G** ;
- **groupe « référence »** : ventes reliées à un DPE **A, B, C ou D**.

Les logements **E** ne sont dans aucun des deux groupes. C'est une classe
intermédiaire, et les mettre d'un côté ou de l'autre brouillerait la
comparaison.

**R5. Indicateur** : le **prix médian au m²** de chaque groupe, puis
l'**écart en %** :
`écart = (médiane passoires − médiane référence) / médiane référence`.
La **médiane** est la valeur du milieu quand on range les prix du plus petit
au plus grand. Contrairement à la moyenne, quelques prix très élevés ne la
font pas bouger.

**R6. Seuil minimum** : une commune n'est classée que si elle a au moins
**10 ventes dans chaque groupe**. Ce seuil est un réglage du code, pas un
chiffre gravé dans le marbre : on vérifiera à l'étape 7 combien de communes il
laisse.

**R7. Classement** : les communes sont rangées de l'écart le plus négatif
(F/G nettement moins chers) au moins négatif.

## 3. Le tableau de bord (Streamlit)

**DOIT :**
- une **carte** des communes classées, colorées selon l'écart ;
- des **filtres** : département, type de bien (maison / appartement) ;
- un **tableau de classement** : commune, type, médiane passoires, médiane
  référence, écart en %, **nombre de ventes de chaque groupe** ;
- un **avertissement visible** : « Un écart de prix ne prouve pas que la
  rénovation en est la cause » ;
- les **sources**, leurs licences et la date des données.

**DEVRAIT :**
- une **fourchette d'incertitude** pour chaque écart (calculée par
  « bootstrap » : on refait le calcul des centaines de fois en tirant les
  ventes au hasard, pour voir de combien le résultat varie) ;
- un **filtre** sur le nombre minimum de ventes (jamais en dessous de 10).

## 4. Ce que la version 1 ne fait PAS

- Pas d'**adresse**, de vente individuelle ni de personne affichée : seulement
  des résultats par commune (règle DVF et respect de la vie privée).
- Pas d'**estimation** du prix d'un logement précis.
- Pas de **coût des travaux**, ni de calcul de rentabilité de la rénovation.
- Pas de **conclusion de cause à effet** : l'outil montre un écart, pas sa
  raison.
- Pas de compte utilisateur, pas de mise à jour en temps réel, pas
  d'**import** des logements du bailleur.
- Pas de service payant.

## 5. Les contraintes

- **Gratuit** : outils libres et hébergement gratuit uniquement.
- **Reproductible** : n'importe qui peut tout recalculer depuis les données
  publiques, avec les commandes du README.
- **Aucune donnée ni aucun secret sur GitHub** (le `.gitignore` les bloque).
- **Non indexé par les moteurs de recherche** (règle DVF) : la façon de le
  garantir sur l'hébergeur gratuit sera vérifiée à l'étape 10.
- **Licences citées** : DVF (data.gouv.fr) et DPE (ADEME), Licence Ouverte 2.0.

## 6. Comment on saura que la version 1 est finie (critères d'acceptation)

| N° | Critère | Vérifié par |
|---|---|---|
| A1 | Chaque `id_mutation` n'apparaît qu'une fois dans la table des ventes | test dbt (étape 9) |
| A2 | Aucune commune classée n'a moins de 10 ventes dans un groupe | test dbt |
| A3 | Aucune colonne d'adresse dans les tables lues par le tableau de bord | test automatique |
| A4 | Les chiffres affichés sont identiques à ceux de la table finale | test Python |
| A5 | La règle de liaison atteint ≥ 80 % de numéros identiques | script de liaison |
| A6 | L'avertissement « écart ≠ cause » est visible sur le tableau de bord | vérification manuelle |
| A7 | La démo est accessible gratuitement par un lien | étape 10 |
| A8 | Les tests se lancent seuls à chaque `git push` (GitHub Actions) | étape 9 |
