
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    linha_id as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
where linha_id is not null
group by linha_id
having count(*) > 1



  
  
      
    ) dbt_internal_test