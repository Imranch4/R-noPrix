-- Critère A5 : au moins taux_numero_min (80 %) des liaisons comparables
-- doivent avoir le même numéro de rue des deux côtés.
-- Un test dbt "échoue" s'il renvoie au moins une ligne.

select
    count(*) filter (where numero_identique)        as numero_identique,
    count(*) filter (where numero_identique is not null) as comparables,
    count(*) filter (where numero_identique) * 1.0
        / nullif(count(*) filter (where numero_identique is not null), 0) as taux
from {{ ref('int_liaison_vente_dpe') }}
having count(*) filter (where numero_identique) * 1.0
        / nullif(count(*) filter (where numero_identique is not null), 0)
       < {{ var('taux_numero_min') }}
