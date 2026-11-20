
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select cnpj
from "armazem_validacao"."marts"."dim_empresa_setor"
where cnpj is null



  
  
      
    ) dbt_internal_test