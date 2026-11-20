
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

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



  
  
      
    ) dbt_internal_test