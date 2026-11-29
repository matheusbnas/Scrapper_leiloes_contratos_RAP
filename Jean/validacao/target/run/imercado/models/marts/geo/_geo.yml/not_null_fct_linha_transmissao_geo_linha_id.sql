
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select linha_id
from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
where linha_id is null



  
  
      
    ) dbt_internal_test