
    
    

with all_values as (

    select
        classe as value_field,
        count(*) as n_records

    from "armazem_validacao"."marts"."qa_completude"
    group by classe

)

select *
from all_values
where value_field not in (
    'completo','esperado','lacuna','a_revisar'
)


