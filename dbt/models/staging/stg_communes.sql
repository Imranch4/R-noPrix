-- Staging communes : une ligne par commune ou arrondissement municipal.
-- Sert à afficher le nom officiel et à placer le centre sur la carte.

select
    code_commune,
    nom_commune,
    code_departement,
    try_cast(population as integer) as population,
    try_cast(longitude as double)   as longitude,
    try_cast(latitude as double)    as latitude
from {{ source('raw', 'communes') }}
