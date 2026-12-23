-- Une ligne par vente : règles R1 et R2 du cahier des charges.
--
-- R1 : une vente = un id_mutation. Les lignes d'une même vente sont regroupées ;
--      le prix total (recopié sur chaque ligne) est pris UNE seule fois.
-- R2 : on garde seulement les ventes classiques ("Vente") de 2022 à 2025 qui
--      contiennent exactement UN logement (maison ou appartement), sans local
--      commercial, avec un prix, une surface et une position. Puis on retire les
--      1 % de prix au m² les plus bas et les 1 % les plus hauts, par département
--      et type de bien (souvent des erreurs ou des ventes particulières).

with lignes as (
    select *
    from {{ ref('stg_dvf_lignes') }}
    where nature_mutation = 'Vente'
      and year(date_vente) between {{ var('annee_min') }} and {{ var('annee_max') }}
),

-- Ce que contient chaque vente
contenu as (
    select
        id_mutation,
        count(*) as nb_lignes_dvf,
        -- un logement = un type + une surface + un numéro de lot ; il peut
        -- apparaître sur plusieurs lignes (une par parcelle)
        count(distinct case when type_local in ('Maison', 'Appartement')
              then concat_ws('|', type_local, surface_bati_m2, coalesce(lot1_numero, ''))
              end) as nb_logements,
        count(*) filter (where type_local like 'Local%') as nb_lignes_local_commercial
    from lignes
    group by id_mutation
),

-- Les informations du logement, une fois par vente
logement as (
    select
        id_mutation,
        any_value(date_vente)        as date_vente,
        any_value(prix_total)        as prix_total,
        any_value(code_departement)  as code_departement,
        any_value(code_commune)      as code_commune,
        any_value(nom_commune)       as nom_commune,
        lower(any_value(type_local)) as type_bien,
        any_value(surface_bati_m2)   as surface_m2,
        any_value(numero_rue)        as numero_rue,
        avg(longitude)               as longitude,
        avg(latitude)                as latitude
    from lignes
    where type_local in ('Maison', 'Appartement')
    group by id_mutation
),

ventes_simples as (
    select
        l.*,
        c.nb_lignes_dvf,
        l.prix_total / l.surface_m2 as prix_m2
    from logement l
    join contenu c using (id_mutation)
    where c.nb_logements = 1
      and c.nb_lignes_local_commercial = 0
      and l.prix_total > 0
      and l.surface_m2 > 0
      and l.latitude is not null
      and l.longitude is not null
),

bornes as (
    select
        code_departement,
        type_bien,
        quantile_cont(prix_m2, 0.01) as prix_m2_min,
        quantile_cont(prix_m2, 0.99) as prix_m2_max
    from ventes_simples
    group by all
)

select
    v.id_mutation,
    v.date_vente,
    year(v.date_vente) as annee,
    v.code_departement,
    v.code_commune,
    v.nom_commune,
    v.type_bien,
    v.surface_m2,
    v.prix_total,
    v.prix_m2,
    v.numero_rue,
    v.nb_lignes_dvf,
    -- position convertie en Lambert 93 (mètres), comme les DPE
    st_x(st_transform(st_point(v.longitude, v.latitude), 'EPSG:4326', 'EPSG:2154')) as x_l93,
    st_y(st_transform(st_point(v.longitude, v.latitude), 'EPSG:4326', 'EPSG:2154')) as y_l93
from ventes_simples v
join bornes b using (code_departement, type_bien)
where v.prix_m2 between b.prix_m2_min and b.prix_m2_max
