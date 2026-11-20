
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    lote_chave as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."fct_cadeia_leilao"
where lote_chave is not null
group by lote_chave
having count(*) > 1



  
  
      
    ) dbt_internal_test