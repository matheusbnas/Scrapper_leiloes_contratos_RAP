
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    grupo as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."dim_grupo_rede"
where grupo is not null
group by grupo
having count(*) > 1



  
  
      
    ) dbt_internal_test