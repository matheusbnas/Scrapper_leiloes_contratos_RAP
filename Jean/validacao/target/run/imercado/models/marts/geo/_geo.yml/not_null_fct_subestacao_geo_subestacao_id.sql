
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select subestacao_id
from "armazem_validacao"."marts"."fct_subestacao_geo"
where subestacao_id is null



  
  
      
    ) dbt_internal_test