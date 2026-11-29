
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        situacao_vinculo as value_field,
        count(*) as n_records

    from "armazem_validacao"."marts"."fct_cadeia_leilao"
    group by situacao_vinculo

)

select *
from all_values
where value_field not in (
    'completo','sem_grupo','sem_contrato','aguardando_contrato'
)



  
  
      
    ) dbt_internal_test