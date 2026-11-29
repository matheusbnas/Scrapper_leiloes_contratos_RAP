
    
    

select
    cnpj as unique_field,
    count(*) as n_records

from "armazem_validacao"."marts"."dim_empresa_setor"
where cnpj is not null
group by cnpj
having count(*) > 1


