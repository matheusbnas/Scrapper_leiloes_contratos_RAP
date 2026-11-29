
    
    

select
    grupo as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."dim_grupo_rede"
where grupo is not null
group by grupo
having count(*) > 1


