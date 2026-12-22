# Étape 1 : le besoin

## 1. L'utilisateur

**Un bailleur** : une personne ou une société qui possède plusieurs logements et
les loue. Exemple fictif : *Claire, responsable du patrimoine d'une petite société
qui possède une quarantaine de logements dans un département.* Elle connaît bien
ses logements, mais elle n'est pas experte en données.

Elle veut vendre une partie de ses logements classés **F ou G** au DPE, aussi
appelés « passoires thermiques ».

## 2. Le contexte

- Depuis le 1er janvier 2025, un logement classé G ne peut plus être proposé à la
  location dans un nouveau bail. Pour les logements F, l'échéance est le
  1er janvier 2028.
- Pour vendre une maison classée F ou G, il faut aussi un **audit énergétique**.
  C'est un diagnostic plus détaillé, payé par le vendeur.
- Pour le bailleur, louer ces logements devient difficile. Il hésite donc entre
  deux choix : **vendre en l'état** ou **rénover puis vendre**.

> ⚠️ Ces règles ont été vérifiées en décembre 2026 sur des sites non officiels. Un
> projet de loi pourrait changer ce calendrier. Il faut vérifier sur
> service-public.fr et Légifrance (loi Climat et Résilience du 22 août 2021)
> avant de s'en servir.

## 3. Le problème

Claire ne peut pas faire étudier tous ses logements en même temps : chaque étude
(devis de travaux, audit, estimation) prend du temps et coûte de l'argent.
Elle se demande donc par où commencer.

Ce qu'il lui manque, c'est la réponse à une question simple :
**« Dans quelles communes un logement F ou G se vend-il nettement moins cher
qu'un logement comparable mieux classé ? »**

Là où cet écart est grand, rénover avant de vendre *pourrait* valoir la peine.
Ces logements méritent donc d'être étudiés en premier.

## 4. L'objectif

Construire un outil gratuit et en ligne qui, à partir des données publiques :

1. calcule, **commune par commune** et **par type de bien** (maison ou
   appartement), l'écart de **prix au m²** entre les logements F/G vendus et les
   logements mieux classés vendus ;
2. classe les communes de l'écart le plus grand au plus petit ;
3. affiche ces résultats sur une carte, avec des filtres.

Claire peut alors comparer cette liste avec ses propres logements et choisir
lesquels étudier en premier.

## 5. Ce que l'outil ne fait pas

- Il **ne dit pas** s'il faut rénover : il aide seulement à choisir *quoi
  étudier en premier*.
- Il **ne calcule pas** le coût des travaux.
- Il **n'estime pas** le prix d'un logement précis.
- Il **ne prouve pas** que la rénovation fait monter le prix. Un écart peut
  venir d'autres causes : l'âge du bâtiment, l'état général, le quartier.
- Il **n'affiche jamais** une adresse ou une personne : uniquement des résultats
  par commune.

## 6. Comment savoir si c'est réussi

- Pour chaque commune affichée, on voit l'écart de prix **et** le nombre de
  ventes utilisées de chaque côté. Sans ce nombre, on ne peut pas juger si
  l'écart est fiable.
- Une commune avec trop peu de ventes n'est pas classée. Le seuil minimum sera
  fixé plus tard, à partir des vraies données.
- Chaque vente n'est comptée qu'une seule fois, même si elle occupe plusieurs
  lignes dans DVF.
- N'importe qui peut refaire tous les calculs à partir des données publiques.
- Le tableau de bord est accessible gratuitement par un lien.

## 7. Ce qu'il reste à vérifier (étape 2)

- **Peut-on relier une vente à son DPE ?** Les deux bases n'ont pas d'identifiant
  commun : il faudra les relier par l'adresse ou la position GPS. On ne sait pas
  encore quelle part des ventes on arrivera à relier.
- **Y a-t-il assez de ventes F ou G par commune** pour que les résultats aient
  du sens ?
- **Quelles sont les licences des données**, c'est-à-dire les règles qui disent
  si on a le droit de les réutiliser et comment ?
- **Par quel département commencer** (59, 69 ou 44) ? On choisira à l'étape 2,
  après avoir vu la taille réelle des fichiers.

## Petit lexique

| Mot | Sens simple |
|---|---|
| **DPE** | Diagnostic de performance énergétique : une note de A (très économe) à G (très énergivore). |
| **DVF** | « Demandes de valeurs foncières » : la liste publique des ventes immobilières (prix, date, surface, lieu). |
| **Passoire thermique** | Logement classé F ou G, qui perd beaucoup de chaleur. |
| **Prix au m²** | Prix de vente divisé par la surface, pour comparer des logements de tailles différentes. |
| **Écart de prix** | Différence entre le prix au m² des F/G et celui des logements mieux classés. |
