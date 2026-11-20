
    
    

select
    linha_id as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
where linha_id is not null
group by linha_id
having count(*) > 1


