-- Critère A2 : aucune commune classée n'a moins de seuil_ventes_min ventes
-- dans un des deux groupes. Le test échoue s'il renvoie une ligne.

select cle, nb_ventes_passoires, nb_ventes_reference
from {{ ref('mart_ecarts_commune') }}
where nb_ventes_passoires < {{ var('seuil_ventes_min') }}
   or nb_ventes_reference < {{ var('seuil_ventes_min') }}
