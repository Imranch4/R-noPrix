-- Critère A5 : dans CHAQUE département, au moins taux_numero_min (80 %) des
-- liaisons comparables doivent avoir le même numéro de rue des deux côtés.
-- (Un taux calculé sur tous les départements ensemble pourrait cacher un
-- département sous le seuil.)
-- Un test dbt "échoue" s'il renvoie au moins une ligne.

select
    v.code_departement,
    count(*) filter (where l.numero_identique)            as numero_identique,
    count(*) filter (where l.numero_identique is not null) as comparables,
    count(*) filter (where l.numero_identique) * 1.0
        / nullif(count(*) filter (where l.numero_identique is not null), 0) as taux
from {{ ref('int_liaison_vente_dpe') }} l
join {{ ref('int_ventes') }} v using (id_mutation)
group by v.code_departement
having count(*) filter (where l.numero_identique) * 1.0
        / nullif(count(*) filter (where l.numero_identique is not null), 0)
       < {{ var('taux_numero_min') }}
