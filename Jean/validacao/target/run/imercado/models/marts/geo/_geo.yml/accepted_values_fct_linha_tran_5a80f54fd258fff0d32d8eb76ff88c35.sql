
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        metodo_identidade as value_field,
        count(*) as n_records

    from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
    group by metodo_identidade

)

select *
from all_values
where value_field not in (
    'curado','sigla_siget','razao_listagem_aneel','razao_polimero','sigla_normalizada','ambiguo','conflito','sem_identidade'
)



  
  
      
    ) dbt_internal_test