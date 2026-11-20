
    
    

select
    subestacao_id as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."fct_subestacao_geo"
where subestacao_id is not null
group by subestacao_id
having count(*) > 1


