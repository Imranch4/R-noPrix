# Étape 2 : la faisabilité

**Question :** peut-on, avec les données publiques gratuites, comparer le prix
de vente des logements F/G à celui des logements mieux classés, commune par
commune ?

**Réponse courte : oui, mais à trois conditions** (voir la section 5).

Échantillon testé : **Loire-Atlantique (44)**, **ventes de 2024**, tous les DPE
du département. Tous les chiffres ci-dessous viennent des scripts du dossier
`src/`, lancés le 22 décembre 2026.

## 1. Les sources et leurs licences

| Source | Producteur | Licence | Contenu de l'échantillon |
|---|---|---|---|
| DVF géolocalisées | data.gouv.fr (à partir des données DGFiP) | Licence Ouverte 2.0 | 1 fichier par année (2021 à 2025) et par département |
| DPE logements existants (depuis juillet 2021) | ADEME | Licence Ouverte 2.0 | 361 715 DPE dans le 44 (du 01/07/2021 au 08/12/2026) |

La **Licence Ouverte 2.0** autorise la réutilisation, même publique, à
condition de **citer la source**.

**DVF ajoute deux règles** (article R112 A-3 du Livre des procédures fiscales,
rappelé sur data.gouv.fr) :
- l'usage des données ne doit pas permettre de **ré-identifier les personnes**,
  même indirectement → on n'affiche que des résultats **par commune** ;
- les données ne doivent pas être **indexées par les moteurs de recherche** →
  à régler lors de la mise en ligne (étape 10).

## 2. Qualité de DVF (ventes 2024, département 44)

| Constat | Chiffre |
|---|---|
| Lignes du fichier | 73 325 |
| Ventes distinctes (`id_mutation`) | 28 602 |
| Ventes dont le prix change d'une ligne à l'autre | 0 |
| Ventes classiques (« Vente ») | 26 888 |
| … avec exactement 1 maison ou 1 appartement | 17 434 |
| … avec 2 logements ou plus | 668 |
| … sans aucun logement (terrains, commerces…) | 8 786 |
| Lignes de logement sans prix | 59 sur 21 363 |
| Lignes de logement sans position GPS | 256 sur 21 363 |

**À retenir :**
- Une vente occupe souvent plusieurs lignes, une par parcelle, dépendance ou
  type de culture. Le **prix total est recopié sur chaque ligne**. Il faut donc
  regrouper par `id_mutation` et ne jamais additionner les prix des lignes.
- Quand une vente contient plusieurs logements, on ne connaît que le prix
  total. Ces ventes sont exclues.
- Piège technique : certaines adresses contiennent une virgule entre
  guillemets. Il faut indiquer à DuckDB le caractère guillemet (`quote='"'`).

## 3. Qualité des DPE (département 44)

| Constat | Chiffre |
|---|---|
| DPE (tous distincts) | 361 715 |
| Classés F / G | 16 260 (4,5 %) / 7 923 (2,2 %) |
| Appartements / maisons / immeubles entiers | 230 608 / 122 708 / 8 399 |
| Sans surface habitable | 8 470 |
| Sans numéro de rue | 25 290 |
| Qui remplacent un ancien DPE | 32 023 |
| Score de géocodage ≥ 0,8 / entre 0,5 et 0,8 / < 0,5 | 86 610 / 243 712 / 31 393 |

Le **score de géocodage** dit à quel point la position GPS de l'adresse est
sûre (1 = certaine). La majorité des DPE ont un score moyen, ce qui limite la
précision de la liaison par la position.

## 4. Test de liaison vente ↔ DPE

Il n'y a **pas d'identifiant commun**. Une vente et un DPE sont reliés s'ils
ont la même commune et le même type de logement, une surface à ±10 %, un DPE
fait **avant** la vente, et des positions proches. Quand plusieurs DPE
conviennent, on garde celui dont la surface est la plus proche.

**Contrôle :** le numéro de rue n'est pas utilisé pour relier. On regarde
ensuite s'il est identique des deux côtés : c'est un indice de bonne liaison.

17 257 ventes testées (ventes d'un seul logement, avec prix, surface et position).

| Distance max | Ventes reliées | Une seule étiquette possible | Numéro de rue identique |
|---|---|---|---|
| 20 m | 6 013 (34,8 %) | 4 886 (28,3 %) | 83,9 % |
| 50 m | 11 131 (64,5 %) | 6 730 (39,0 %) | 68,1 % |
| 100 m | 13 292 (77,0 %) | 5 816 (33,7 %) | 53,2 % |

Ventes reliées à un DPE F ou G : **562** à 20 m, **948** à 50 m, **1 154** à 100 m.
Le DPE retenu date en général (médiane) de **6 à 13 mois avant la vente**,
ce qui est cohérent : on fait le DPE pour mettre le logement en vente.

**Limites de ce contrôle**
- Un numéro identique ne prouve pas qu'on a le bon logement. Dans un
  immeuble, deux appartements de même surface ont le même numéro de rue.
- Un numéro différent ne prouve pas une erreur : les adresses de DVF ne sont
  pas toujours exactes.
- On ne connaît donc pas le **vrai** taux d'erreur. On sait seulement qu'il
  augmente nettement avec la distance.

**Volume par commune** (liaison à 50 m) : nombre de groupes « commune + type
de bien » ayant au moins N ventes F/G **et** N ventes A à D.

| N minimum de chaque côté | Groupes utilisables |
|---|---|
| 5 | 46 |
| 10 | 17 |
| 20 | 8 |
| 30 | 3 |

## 5. Conclusion : faisable, à trois conditions

1. **Prendre plusieurs années de ventes.** Une seule année donne trop peu de
   communes comparables. Les DPE de cette base commencent en juillet 2021, donc
   les ventes de 2022 à 2025 sont les plus utiles. Combien de communes on
   gagnera : **on ne le sait pas encore**, il faudra le mesurer.
2. **Préférer une liaison stricte.** On accepte de relier moins de ventes pour
   relier juste : une distance courte (20 m), éventuellement avec la condition
   « même numéro de rue ». Le réglage final sera choisi à l'étape 6.
3. **Ne classer que les communes qui ont assez de ventes** de chaque côté, et
   toujours afficher ce nombre. Le seuil (5, 10…) sera fixé au cahier des
   charges (étape 3).

**Autres limites connues**
- Les DPE faits avant juillet 2021 sont dans une autre base, pas utilisée ici :
  certaines ventes ne trouvent pas leur DPE pour cette raison.
- La surface DVF (`surface_reelle_bati`) et la surface DPE (surface
  habitable) ne sont pas calculées exactement de la même façon.
- Un écart de prix entre F/G et les autres classes **ne prouve pas** que la
  rénovation en est la cause : les logements F/G sont aussi souvent plus
  anciens, plus petits ou situés ailleurs dans la commune.

## Refaire ces calculs

```
.venv\Scripts\python.exe src\telecharger_donnees.py --annees 2024
.venv\Scripts\python.exe src\verifier_qualite.py
.venv\Scripts\python.exe src\tester_liaison.py
```
