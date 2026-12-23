-- Liaison vente ↔ DPE : règle R3 du cahier des charges.
--
-- DVF et DPE n'ont pas d'identifiant commun. Un DPE est "candidat" pour une
-- vente s'il a : la même commune, le même type de logement, une surface proche
-- (± ecart_surface_max), une date AVANT la vente, et une position à moins de
-- distance_max_m mètres. Parmi les candidats, on garde le meilleur : surface la
-- plus proche, puis position la plus proche, puis DPE le plus récent.
--
-- Contrôle (critère A5) : le numéro de rue n'est PAS utilisé pour relier ; on
-- regarde ensuite s'il est identique des deux côtés (test liaison_taux_numero).

with ventes as (
    select * from {{ ref('int_ventes') }}
),

dpe as (
    select * from {{ ref('stg_dpe') }}
    where type_batiment in ('maison', 'appartement')
      and surface_habitable_m2 > 0
),

candidats as (
    select
        v.id_mutation,
        d.numero_dpe,
        d.etiquette_dpe,
        d.date_dpe,
        sqrt(power(v.x_l93 - d.x_l93, 2) + power(v.y_l93 - d.y_l93, 2)) as distance_m,
        abs(d.surface_habitable_m2 - v.surface_m2) / v.surface_m2      as ecart_surface,
        v.date_vente - d.date_dpe                                       as jours_avant_vente,
        regexp_extract(v.numero_rue, '^[0-9]+')                         as num_vente,
        regexp_extract(d.numero_rue, '^[0-9]+')                         as num_dpe
    from ventes v
    join dpe d
      on  d.code_commune  = v.code_commune
      and d.type_batiment = v.type_bien
      and d.date_dpe     <= v.date_vente
      and d.surface_habitable_m2 between v.surface_m2 * (1 - {{ var('ecart_surface_max') }})
                                     and v.surface_m2 * (1 + {{ var('ecart_surface_max') }})
      -- filtre rapide en carré avant le calcul exact de la distance
      and abs(v.x_l93 - d.x_l93) <= {{ var('distance_max_m') }}
      and abs(v.y_l93 - d.y_l93) <= {{ var('distance_max_m') }}
    where sqrt(power(v.x_l93 - d.x_l93, 2) + power(v.y_l93 - d.y_l93, 2)) <= {{ var('distance_max_m') }}
),

avec_rang as (
    select
        *,
        count(*) over (partition by id_mutation)                       as nb_candidats,
        count(distinct etiquette_dpe) over (partition by id_mutation)  as nb_etiquettes_candidates,
        row_number() over (
            partition by id_mutation
            order by ecart_surface, distance_m, jours_avant_vente, numero_dpe
        ) as rang
    from candidats
)

select
    id_mutation,
    numero_dpe,
    etiquette_dpe,
    date_dpe,
    distance_m,
    ecart_surface,
    jours_avant_vente,
    nb_candidats,
    nb_etiquettes_candidates,
    -- contrôle : vrai / faux si les deux numéros existent, vide sinon
    case when num_vente <> '' and num_dpe <> '' then num_vente = num_dpe end as numero_identique
from avec_rang
where rang = 1
