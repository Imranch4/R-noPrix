# Étape 7 : l'analyse des écarts de prix

**Question :** à commune et type de bien comparables, les logements classés
**F ou G** se vendent-ils moins cher au m² que les logements classés **A à D** ?

> ⚠️ **Un écart de prix ne prouve pas que la rénovation en est la cause.**
> Les logements F/G diffèrent des autres sur d'autres points (âge, taille,
> état, emplacement dans la commune), voir la section 4.

Données : ventes DVF 2022 à 2025 reliées à un DPE (règle à 15 m), dans le 44,
le 59 et le 69. Chiffres produits par `src/analyser_ecarts.py` le
23 décembre 2026.

## 1. Méthode, en bref

- Pour chaque commune et type de bien : **prix médian au m²** des ventes F/G,
  et celui des ventes A à D. Les ventes E sont mises de côté.
- **Écart** = (médiane F/G − médiane A-D) / médiane A-D. Par exemple, −20 %
  veut dire que les F/G se vendent 20 % moins cher au m².
- Seules les communes avec **au moins 10 ventes de chaque côté** sont
  classées.
- **Fourchette à 95 %** (bootstrap, 1 000 tirages, graine fixe). On tire les
  ventes au hasard avec remise et on recalcule l'écart à chaque fois. La
  fourchette contient 95 % des écarts obtenus.
  - Toute la fourchette est sous 0 → « **F/G nettement moins chers** ».
  - La fourchette contient 0 → « **écart incertain** ».
- Contrôle : les 134 écarts sont bien à l'intérieur de leur propre fourchette.

## 2. Vue d'ensemble

| Département | Type | Communes classées | Écart médian | Écart le plus bas / le plus haut | Nettement moins chers | Incertains | Nettement plus chers |
|---|---|---|---|---|---|---|---|
| 44 | appartement | 5 | −17,6 % | −22,2 % / −4,5 % | 3 | 2 | 0 |
| 44 | maison | 28 | −12,7 % | −44,8 % / +31,9 % | 7 | 20 | 1 |
| 59 | appartement | 12 | −13,5 % | −27,1 % / +4,3 % | 6 | 6 | 0 |
| 59 | maison | 61 | −21,7 % | −47,5 % / +18,7 % | 47 | 14 | 0 |
| 69 | appartement | 20 | −11,3 % | −27,8 % / +6,6 % | 10 | 10 | 0 |
| 69 | maison | 8 | −2,0 % | −25,1 % / +11,8 % | 1 | 7 | 0 |
| **Total** | | **134** | | | **74** | **59** | **1** |

**Ce qu'on peut dire :**
- Dans les six groupes, l'écart **médian** est négatif : en général, les F/G
  se vendent moins cher au m² que les A-D de la même commune.
- C'est le plus marqué pour les **maisons du Nord** : 47 communes sur 61 ont
  un écart net, et l'écart médian vaut −21,7 %.
- Pour les **maisons du Rhône**, c'est le plus faible : 8 communes seulement,
  et 7 écarts incertains. On ne peut presque rien conclure.
- Une commune (maisons, 44) a des F/G **nettement plus chers**. Avec 134
  fourchettes à 95 %, on s'attend à ce qu'environ 5 % d'entre elles (6 ou 7)
  se trompent par simple hasard. Un résultat isolé ne doit donc pas être
  sur-interprété.

## 3. Les plus grands écarts

Les 3 premières communes de chaque groupe (rang 1 = F/G les moins chers par
rapport aux A-D). « n » = nombre de ventes. Fourchette en points de %.

| Dép. | Type | Commune | n F/G | n A-D | Médiane F/G (€/m²) | Médiane A-D (€/m²) | Écart | Fourchette 95 % |
|---|---|---|---|---|---|---|---|---|
| 44 | appart. | Saint-Nazaire | 72 | 434 | 2 323 | 2 987 | −22,2 % | −27,5 à −14,2 |
| 44 | appart. | Le Pouliguen | 15 | 44 | 4 242 | 5 357 | −20,8 % | −31,9 à −3,6 |
| 44 | appart. | Rezé | 26 | 226 | 2 495 | 3 029 | −17,6 % | −24,3 à +4,3 |
| 44 | maison | Donges | 23 | 59 | 1 308 | 2 370 | −44,8 % | −52,0 à −32,0 |
| 44 | maison | Ancenis-Saint-Géréon | 11 | 44 | 1 905 | 2 616 | −27,2 % | −36,5 à +20,9 |
| 44 | maison | Blain | 15 | 71 | 1 859 | 2 463 | −24,5 % | −39,0 à −16,0 |
| 59 | appart. | Loos | 12 | 53 | 2 146 | 2 944 | −27,1 % | −38,0 à −11,8 |
| 59 | appart. | Tourcoing | 43 | 226 | 1 352 | 1 804 | −25,1 % | −30,0 à −17,7 |
| 59 | appart. | Douai | 10 | 143 | 1 348 | 1 658 | −18,7 % | −28,6 à +0,2 |
| 59 | maison | Avesnes-les-Aubert | 10 | 12 | 668 | 1 273 | −47,5 % | −57,3 à −8,1 |
| 59 | maison | Hautmont | 12 | 27 | 692 | 1 121 | −38,3 % | −55,9 à −7,6 |
| 59 | maison | Caudry | 21 | 63 | 690 | 1 107 | −37,6 % | −52,8 à −18,3 |
| 69 | appart. | Vénissieux | 11 | 230 | 2 063 | 2 859 | −27,8 % | −37,6 à −14,1 |
| 69 | appart. | Décines-Charpieu | 21 | 99 | 2 376 | 3 179 | −25,3 % | −32,0 à −7,9 |
| 69 | appart. | L'Arbresle | 10 | 40 | 1 971 | 2 622 | −24,9 % | −46,3 à −13,2 |
| 69 | maison | Chabanière | 10 | 17 | 2 477 | 3 306 | −25,1 % | −48,3 à −1,7 |
| 69 | maison | Bron | 15 | 19 | 3 936 | 4 677 | −15,8 % | −32,5 à +0,3 |
| 69 | maison | Villeurbanne | 21 | 39 | 4 211 | 4 329 | −2,7 % | −12,8 à +12,3 |

**À noter :** un grand écart avec peu de ventes donne souvent une fourchette
large, comme à Ancenis-Saint-Géréon (de −36,5 à +20,9). Le classement doit
donc toujours se lire **avec la fourchette**, pas seulement avec l'écart.

## 4. Pourquoi un écart n'est pas une preuve

Ventes reliées des communes classées : les F/G ressemblent-ils aux A-D ?

| Dép. | Type | Groupe | Ventes | Surface médiane | Année de construction médiane | Construits avant 1975 |
|---|---|---|---|---|---|---|
| 44 | appart. | A-D | 3 164 | 51 m² | 1980 | 47,0 % |
| 44 | appart. | F/G | 470 | 40 m² | 1947 | 99,6 % |
| 44 | maison | A-D | 3 275 | 96 m² | 1988 | 31,1 % |
| 44 | maison | F/G | 572 | 74 m² | 1949 | 95,7 % |
| 59 | appart. | A-D | 3 435 | 50 m² | 1970 | 55,1 % |
| 59 | appart. | F/G | 560 | 45 m² | 1948 | 94,3 % |
| 59 | maison | A-D | 6 197 | 91 m² | 1970 | 57,0 % |
| 59 | maison | F/G | 1 369 | 82 m² | 1948 | 97,3 % |
| 69 | appart. | A-D | 8 467 | 62 m² | 1982 | 45,1 % |
| 69 | appart. | F/G | 1 005 | 45 m² | 1948 | 95,5 % |
| 69 | maison | A-D | 338 | 94 m² | 1989 | 25,7 % |
| 69 | maison | F/G | 114 | 80 m² | 1952 | 95,5 % |

Dans tous les groupes, les F/G sont **beaucoup plus anciens**. Plus de 94 %
ont été construits avant 1975, et leur année médiane est vers 1950, contre
1970 à 1989 pour les A-D. Ils sont aussi **plus petits**.

Un logement ancien peut se vendre moins cher pour d'autres raisons que son
DPE : son état général, ses équipements, sa distribution ou son quartier.
L'écart mesuré **mélange** donc l'effet du DPE et l'effet de ces autres
différences. On ne peut pas savoir, avec ces seules données, quelle part de
l'écart disparaîtrait après une rénovation.

## 5. Ce que l'outil permet de faire, et ce qu'il ne permet pas

**Oui :** repérer les communes où les F/G se vendent nettement moins cher
que les A-D. Dans ces communes, il est **plus probable** qu'étudier une
rénovation avant la vente vaille la peine. Elles sont donc à étudier en
premier.

**Non :** dire combien une rénovation rapporterait, ou qu'elle rapporterait
quoi que ce soit. Pour cela, il faudrait au minimum comparer des logements de
même époque et de même taille, ou suivre des logements avant et après travaux.
Ce serait une piste pour une version 2.

## 6. Autres limites

- Seules les ventes reliées à un DPE sont utilisées (environ une sur cinq),
  et elles peuvent ne pas représenter tout le marché.
- Les fourchettes ne tiennent compte que du hasard de l'échantillon, pas des
  erreurs de liaison vente ↔ DPE.
- Dans le Rhône, le contrôle de liaison est juste au seuil (80,0 %).
- Dans Lyon, chaque arrondissement est traité comme une commune.

## Refaire l'analyse

```
cd dbt
..\.venv\Scripts\dbt.exe build
cd ..
.venv\Scripts\python.exe src\analyser_ecarts.py
```
