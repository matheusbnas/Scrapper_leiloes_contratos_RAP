
    

    create  table
      "armazem_validacao"."marts"."fct_linha_transmissao_geo__dbt_tmp"
  
    
    as (
      -- Linhas de transmissão (EPE) com a concessionária identificada (CNPJ, método e evidência) e o grupo
-- econômico atual (Polímero + âncoras). Geometria original em WKT (EPSG:4674); coords_desenho só para o mapa.
select
    l.linha_id, l.situacao_planejamento, l.nome, l.tensao_kv, l.extensao_km, l.ano_operacao, l.ano_planejado,
    loc.ufs, loc.qtd_municipios, loc.municipios, loc.codigo_ibge as codigo_ibge_municipio_principal,
    l.concessionaria_epe, l.sigla_epe, i.cnpj, i.metodo_identidade, i.evidencia as evidencia_identidade,
    o.nome_agente,
    coalesce(g.grupo_controle, case when g.sem_grupo then '(sem grupo identificado)' end,
             case when i.cnpj is not null then '(sem declaração no Polímero)' end, '(concessionária sem identidade)') as grupo_controle,
    g.papel_controle,
    g.participacoes_nao_controladoras,
    coalesce(g.grupo_controle like '%TAESA%', false) as eh_grupo_taesa,
    l.tipo_geometria, l.geometria_wkt, l.lon, l.lat, l.coords_desenho, l.extensao_declarada_epe,
    l.fonte_id, l.camada || '.shp, feição ' || cast(l.feicao as varchar) as localizador, l.sha256_fonte
from "armazem_validacao"."staging"."stg_epe__linhas" l
left join "armazem_validacao"."intermediate"."int_epe__identidade_concessionaria" i using (concessionaria_epe)
left join "armazem_validacao"."intermediate"."int_grupos__grupo_atual_agente" g on g.agente_cnpj = i.cnpj
left join "armazem_validacao"."intermediate"."int_epe__localizacao" loc on loc.tipo = 'linha' and loc.id = l.linha_id
left join (select agente_cnpj, any_value(agente_nome order by ano desc, trimestre desc) as nome_agente
           from "armazem_validacao"."staging"."stg_polimero__cadeias" where nivel = 0 group by 1) o on o.agente_cnpj = i.cnpj
    );
    
  