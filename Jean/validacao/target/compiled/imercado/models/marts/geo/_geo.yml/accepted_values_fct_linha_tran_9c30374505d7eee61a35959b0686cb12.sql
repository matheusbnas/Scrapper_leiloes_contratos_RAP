
    
    

with all_values as (

    select
        situacao_planejamento as value_field,
        count(*) as n_records

    from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
    group by situacao_planejamento

)

select *
from all_values
where value_field not in (
    'existente','planejada'
)


