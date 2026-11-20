
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select lote_chave
from "armazem_validacao"."marts"."fct_cadeia_leilao"
where lote_chave is null



  
  
      
    ) dbt_internal_test