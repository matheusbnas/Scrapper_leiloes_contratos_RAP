
    

    create  table
      "armazem_validacao"."marts"."dim_grupo_rede__dbt_tmp"
  
    
    as (
      -- Rede física por grupo econômico (EPE): km de LT existente e planejada por faixa de tensão e subestações.
-- Linha com mais de um grupo (controle compartilhado) conta inteira para cada grupo do texto.
with l as (select * from "armazem_validacao"."marts"."fct_linha_transmissao_geo"),
s as (select * from "armazem_validacao"."marts"."fct_subestacao_geo")
select
    l.grupo_controle as grupo,
    count(distinct l.cnpj)                                                           as concessionarias,
    count(*) filter (where l.situacao_planejamento = 'existente')                    as lts_existentes,
    round(sum(l.extensao_km) filter (where l.situacao_planejamento = 'existente'), 1) as km_existente,
    round(sum(l.extensao_km) filter (where l.situacao_planejamento = 'existente' and l.tensao_kv >= 440), 1) as km_existente_440kv_mais,
    round(sum(l.extensao_km) filter (where l.situacao_planejamento = 'existente' and l.tensao_kv between 300 and 439), 1) as km_existente_345kv,
    round(sum(l.extensao_km) filter (where l.situacao_planejamento = 'existente' and l.tensao_kv < 300), 1) as km_existente_ate_230kv,
    count(*) filter (where l.situacao_planejamento = 'planejada')                    as lts_planejadas_atribuidas,
    (select count(*) from s where s.grupo_controle = l.grupo_controle and s.situacao_planejamento = 'existente') as subestacoes_existentes,
    round(100.0 * sum(l.extensao_km) filter (where l.situacao_planejamento = 'existente')
          / (select sum(extensao_km) from l x where x.situacao_planejamento = 'existente'), 2) as pct_km_existente_brasil
from l
group by 1
    );
    
  