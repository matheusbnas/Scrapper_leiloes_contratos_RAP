
    

    create  table
      "armazem_validacao"."marts"."dim_empresa_setor__dbt_tmp"
  
    
    as (
      -- Ficha de cada empresa do setor de transmissão (titulares, agentes e participantes): cadastro da Receita,
-- registro na CVM, grupo econômico atual e atuação no setor (contratos, RAP, rede, leilões candidatos).
with universo as (
    select cnpj from "armazem_validacao"."staging"."stg_receita__empresas"
    union select titular_cnpj from "armazem_validacao"."marts"."dim_contrato_transmissao" where titular_cnpj is not null
),
contratos as (
    select titular_cnpj as cnpj, count(*) as contratos_titular, round(sum(rap_siget_mm), 2) as rap_siget_mm,
           min(data_assinatura) as primeiro_contrato, max(data_assinatura) as ultimo_contrato
    from "armazem_validacao"."marts"."dim_contrato_transmissao" group by 1
),
rede as (
    select cnpj, round(sum(extensao_km) filter (where situacao_planejamento = 'existente'), 1) as km_lt_existente,
           count(*) filter (where situacao_planejamento = 'existente') as lts_existentes
    from "armazem_validacao"."marts"."fct_linha_transmissao_geo" where cnpj is not null group by 1
),
lotes as (select cnpj_candidato as cnpj, count(distinct lote_chave) as lotes_vencidos_candidato
          from "armazem_validacao"."marts"."fct_vencedor_candidato" where cnpj_candidato is not null group by 1),
socios as (select cnpj, count(*) as socios_qsa, count(*) filter (where tipo_socio = 'PJ') as socios_pj
           from "armazem_validacao"."staging"."stg_receita__socios" group by 1),
cvm as (select * from "armazem_validacao"."staging"."stg_cvm__cadastro"
        qualify row_number() over (partition by cnpj order by (situacao_registro = 'ATIVO') desc, data_registro desc) = 1)
select
    u.cnpj,
    coalesce(r.razao_social, cvm.denominacao_social)      as razao_social,
    r.nome_fantasia, r.situacao_cadastral, r.data_situacao_cadastral, r.motivo_situacao, r.data_abertura,
    r.natureza_juridica, r.porte, r.capital_social_brl, r.cnae_principal, r.cnae_principal_descricao, r.uf, r.municipio,
    cvm.codigo_cvm, cvm.situacao_registro as situacao_cvm, cvm.controle_acionario as controle_acionario_cvm,
    cvm.setor_atividade as setor_cvm,
    g.grupo_controle, g.papel_controle, g.participacoes_nao_controladoras,
    coalesce(c.contratos_titular, 0) as contratos_titular, c.rap_siget_mm, c.primeiro_contrato, c.ultimo_contrato,
    rd.km_lt_existente, rd.lts_existentes, coalesce(l.lotes_vencidos_candidato, 0) as lotes_vencidos_candidato,
    coalesce(s.socios_qsa, 0) as socios_qsa, coalesce(s.socios_pj, 0) as socios_pj,
    r.arquivo as arquivo_receita, r.cnpj is not null as tem_cadastro_receita
from universo u
left join "armazem_validacao"."staging"."stg_receita__empresas" r using (cnpj)
left join cvm using (cnpj)
left join "armazem_validacao"."intermediate"."int_grupos__grupo_atual_agente" g on g.agente_cnpj = u.cnpj
left join contratos c using (cnpj)
left join rede rd using (cnpj)
left join lotes l using (cnpj)
left join socios s using (cnpj)
    );
    
  