-- Écarts de prix par commune et type de bien : règles R4 à R7.
--
-- R4 : deux groupes. "passoires" = DPE F ou G ; "référence" = DPE A, B, C ou D.
--      Les DPE E ne sont dans aucun groupe.
-- R5 : prix médian au m² de chaque groupe, puis écart en %.
-- R6 : seulement les communes avec au moins seuil_ventes_min ventes dans CHAQUE
--      groupe. Cela protège aussi la vie privée : une "médiane" de 1 ou 2 ventes
--      serait le prix d'une vente précise.
-- R7 : rang 1 = écart le plus négatif (F/G nettement moins chers), par
--      département et type de bien.
--
-- Cette table ne contient AUCUNE adresse ni AUCUNE vente individuelle.
-- RAPPEL : un écart de prix ne prouve pas que la rénovation en est la cause.

with ventes_reliees as (
    select
        v.code_departement,
        v.code_commune,
        v.nom_commune as nom_commune_dvf,
        v.type_bien,
        v.prix_m2,
        case
            when l.etiquette_dpe in ('F', 'G')           then 'passoires'
            when l.etiquette_dpe in ('A', 'B', 'C', 'D') then 'reference'
        end as groupe
    from {{ ref('int_ventes') }} v
    join {{ ref('int_liaison_vente_dpe') }} l using (id_mutation)
),

par_commune as (
    select
        code_departement,
        code_commune,
        any_value(nom_commune_dvf) as nom_commune_dvf,
        type_bien,
        count(*) filter (where groupe = 'passoires')                 as nb_ventes_passoires,
        count(*) filter (where groupe = 'reference')                 as nb_ventes_reference,
        median(prix_m2) filter (where groupe = 'passoires')          as prix_m2_median_passoires,
        median(prix_m2) filter (where groupe = 'reference')          as prix_m2_median_reference
    from ventes_reliees
    where groupe is not null
    group by code_departement, code_commune, type_bien
),

classees as (
    select
        *,
        (prix_m2_median_passoires - prix_m2_median_reference)
            / prix_m2_median_reference as ecart_pct
    from par_commune
    where nb_ventes_passoires >= {{ var('seuil_ventes_min') }}
      and nb_ventes_reference >= {{ var('seuil_ventes_min') }}
)

select
    c.code_departement,
    c.code_commune,
    coalesce(co.nom_commune, c.nom_commune_dvf) as nom_commune,
    c.type_bien,
    c.code_commune || '-' || c.type_bien        as cle,
    c.nb_ventes_passoires,
    c.nb_ventes_reference,
    round(c.prix_m2_median_passoires)           as prix_m2_median_passoires,
    round(c.prix_m2_median_reference)           as prix_m2_median_reference,
    round(c.ecart_pct, 4)                       as ecart_pct,
    rank() over (
        partition by c.code_departement, c.type_bien
        order by c.ecart_pct
    )                                           as rang,
    co.population,
    co.longitude,
    co.latitude
from classees c
left join {{ ref('stg_communes') }} co using (code_commune)
