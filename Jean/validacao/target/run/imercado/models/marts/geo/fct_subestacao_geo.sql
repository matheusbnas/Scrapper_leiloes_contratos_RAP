
    

    create  table
      "armazem_validacao"."marts"."fct_subestacao_geo__dbt_tmp"
  
    
    as (
      -- Subestações (EPE) com concessionária identificada e grupo econômico atual. Ponto em WKT (EPSG:4674).
select
    s.subestacao_id, s.situacao_planejamento, s.nome, s.tensoes_kv, s.tensao_max_kv, s.ano_operacao,
    coalesce(s.codigo_municipio_ibge, loc.codigo_ibge) as codigo_municipio_ibge, loc.municipio, loc.uf,
    case when s.codigo_municipio_ibge is not null then 'EPE' when loc.codigo_ibge is not null then 'IBGE (ponto no polígono)' end as origem_municipio,
    s.concessionaria_epe, s.sigla_epe, i.cnpj, i.metodo_identidade, i.evidencia as evidencia_identidade,
    coalesce(g.grupo_controle, case when g.sem_grupo then '(sem grupo identificado)' end,
             case when i.cnpj is not null then '(sem declaração no Polímero)' end, '(concessionária sem identidade)') as grupo_controle,
    g.papel_controle,
    g.participacoes_nao_controladoras,
    coalesce(g.grupo_controle like '%TAESA%', false) as eh_grupo_taesa,
    s.geometria_wkt, s.lon, s.lat,
    s.fonte_id, s.camada || '.shp, feição ' || cast(s.feicao as varchar) as localizador, s.sha256_fonte
from "armazem_validacao"."staging"."stg_epe__subestacoes" s
left join "armazem_validacao"."intermediate"."int_epe__identidade_concessionaria" i using (concessionaria_epe)
left join "armazem_validacao"."intermediate"."int_grupos__grupo_atual_agente" g on g.agente_cnpj = i.cnpj
left join "armazem_validacao"."intermediate"."int_epe__localizacao" loc on loc.tipo = 'subestacao' and loc.id = s.subestacao_id
    );
    
  