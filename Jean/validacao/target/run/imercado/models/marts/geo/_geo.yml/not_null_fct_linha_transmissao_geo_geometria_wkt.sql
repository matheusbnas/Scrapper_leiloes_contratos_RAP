
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select geometria_wkt
from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
where geometria_wkt is null



  
  
      
    ) dbt_internal_test