
    
    

with all_values as (

    select
        severidade as value_field,
        count(*) as n_records

    from "armazem_validacao"."marts"."qa_divergencias_empresas"
    group by severidade

)

select *
from all_values
where value_field not in (
    'alta','media','baixa','informativa'
)


