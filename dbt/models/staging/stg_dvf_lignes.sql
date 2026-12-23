-- Staging DVF : une ligne du fichier brut = une ligne ici.
-- On garde seulement les colonnes utiles, avec des noms clairs et les bons types.
-- ATTENTION : une vente occupe souvent plusieurs lignes, et son prix total est
-- recopié sur chacune. On ne regroupe PAS ici : c'est le rôle de int_ventes.
-- Les noms de rue ne sont pas gardés (minimisation des données).

select
    id_mutation,
    cast(date_mutation as date)              as date_vente,
    nature_mutation,
    try_cast(valeur_fonciere as double)      as prix_total,
    code_departement,
    code_commune,
    nom_commune,
    adresse_numero                           as numero_rue,
    id_parcelle,
    lot1_numero,
    type_local,
    try_cast(surface_reelle_bati as double)  as surface_bati_m2,
    try_cast(nombre_pieces_principales as integer) as nombre_pieces_principales,
    try_cast(longitude as double)            as longitude,
    try_cast(latitude as double)             as latitude
from {{ source('raw', 'dvf') }}
