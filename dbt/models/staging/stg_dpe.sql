-- Staging DPE : un diagnostic par ligne, colonnes utiles seulement, bons types.
-- Les noms de rue ne sont pas gardés (minimisation des données) : la liaison
-- utilise la position (x, y), et le numéro de rue sert seulement de contrôle.
-- On écarte les anciens DPE qui ont été remplacés par un DPE plus récent.

with source as (
    select * from {{ source('raw', 'dpe') }}
),

remplaces as (
    select distinct numero_dpe_remplace as numero_dpe
    from source
    where numero_dpe_remplace is not null
)

select
    numero_dpe,
    cast(date_etablissement_dpe as date)              as date_dpe,
    etiquette_dpe,
    type_batiment,
    try_cast(surface_habitable_logement as double)    as surface_habitable_m2,
    try_cast(annee_construction as integer)           as annee_construction,
    periode_construction,
    left(code_insee_ban, 2)                           as code_departement,
    code_insee_ban                                    as code_commune,
    nom_commune_ban                                   as nom_commune,
    numero_voie_ban                                   as numero_rue,
    try_cast(score_ban as double)                     as score_ban,
    try_cast(coordonnee_cartographique_x_ban as double) as x_l93,   -- Lambert 93, en mètres
    try_cast(coordonnee_cartographique_y_ban as double) as y_l93
from source
where numero_dpe not in (select numero_dpe from remplaces)
