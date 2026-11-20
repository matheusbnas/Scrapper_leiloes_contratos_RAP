
  
  create view "armazem_validacao"."intermediate"."int_epe__linha_contrato__dbt_tmp" as (
    -- Ligação linha de transmissão (EPE) -> módulo de LT (SIGET) -> contrato. Chave de casamento, sem nome livre:
--   tensão nominal (kV) + par de subestações (origem/destino, sem ordem, nome normalizado) [+ circuito].
--   forte: par + tensão + circuito iguais e um único módulo; media: par + tensão, circuito não informado ou
--   coincidente, um único contrato para o par; extensão EPE x SIGET dentro de 20% é confirmação adicional.
--   Mais de um contrato possível = ambíguo (não liga). Curadoria 'linha_contrato' prevalece.
with epe as (
    select linha_id, nome, tensao_kv, extensao_km, cnpj as cnpj_epe,
           regexp_extract(nome, '^(?:SECC\s+)?LT\s+([0-9.,]+)\s*kV\s+(.+?)\s+-\s+(.+?)(?:,\s*C\s*([0-9]+).*|\s*\(.*\)|,.*)?$', ['kv', 'a', 'b', 'c']) as p
    from "armazem_validacao"."marts"."fct_linha_transmissao_geo"
    where situacao_planejamento = 'existente' and nome not ilike 'SECC%'
),
epe_n as (
    select linha_id, nome, tensao_kv, extensao_km, cnpj_epe,
           trim(regexp_replace(upper(strip_accents(coalesce(cast(regexp_replace(p.a, '^(SE|UHE|UTE|USINA)\s+', '', 'i') as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) as se_a,
           trim(regexp_replace(upper(strip_accents(coalesce(cast(regexp_replace(p.b, '^(SE|UHE|UTE|USINA)\s+', '', 'i') as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) as se_b,
           try_cast(nullif(p.c, '') as integer) as circuito
    from epe where p.a <> ''
),
siget as (
    select m.*, c.ide_ccd, k.contrato, k.cnpj as titular_cnpj,
           trim(regexp_replace(upper(strip_accents(coalesce(cast(m.se_origem as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) as se_o, trim(regexp_replace(upper(strip_accents(coalesce(cast(m.se_destino as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) as se_d
    from "armazem_validacao"."staging"."stg_siget__lt_modulo" m
    join "armazem_validacao"."staging"."stg_siget__contrato_modulo" c using (ide_mdl)
    join "armazem_validacao"."staging"."stg_siget__contratos" k on k.ide_ccd = c.ide_ccd
),
cand as (
    select e.linha_id, s.contrato, s.ide_mdl, s.nome_lt, s.titular_cnpj, s.extensao_km as km_siget, s.circuito as circuito_siget,
           s.linha_fonte, e.extensao_km as km_epe, e.cnpj_epe, e.circuito as circuito_epe,
           (e.circuito is not null and e.circuito = s.circuito) as circuito_igual
    from epe_n e join siget s
      on abs(coalesce(s.tensao_kv, 0) - coalesce(e.tensao_kv, -1)) <= 5
     and ((s.se_o = e.se_a and s.se_d = e.se_b) or (s.se_o = e.se_b and s.se_d = e.se_a))
),
agreg as (
    select linha_id,
           count(distinct contrato) as contratos,
           count(distinct contrato) filter (where circuito_igual) as contratos_circuito,
           any_value(contrato order by circuito_igual desc, abs(km_siget - km_epe)) as contrato,
           any_value(ide_mdl order by circuito_igual desc, abs(km_siget - km_epe)) as ide_mdl,
           any_value(nome_lt order by circuito_igual desc, abs(km_siget - km_epe)) as nome_lt_siget,
           any_value(km_siget order by circuito_igual desc, abs(km_siget - km_epe)) as km_siget,
           any_value(titular_cnpj order by circuito_igual desc, abs(km_siget - km_epe)) as titular_cnpj,
           any_value(linha_fonte order by circuito_igual desc, abs(km_siget - km_epe)) as siget_linha,
           any_value(km_epe) as km_epe, any_value(cnpj_epe) as cnpj_epe, bool_or(circuito_igual) as circuito_igual,
           string_agg(distinct contrato, '; ') as contratos_possiveis
    from cand group by 1
),
cur as (select chave as linha_id, valor as contrato, decisao_id, responsavel, justificativa
        from "armazem_validacao"."staging"."stg_curadoria__identidade" where tipo = 'linha_contrato')
select
    coalesce(cur.linha_id, a.linha_id)                                         as linha_id,
    coalesce(cur.contrato, case when a.contratos = 1 or a.contratos_circuito = 1 then a.contrato end) as contrato,
    case when cur.contrato is not null then 'curado'
         when a.contratos_circuito = 1 then 'forte'
         when a.contratos = 1 then 'media'
         else 'ambiguo' end                                                    as forca,
    a.ide_mdl, a.nome_lt_siget, a.km_epe, a.km_siget,
    a.km_siget is not null and a.km_epe > 0 and abs(a.km_siget - a.km_epe) / a.km_epe <= 0.2 as extensao_confere,
    a.titular_cnpj, a.cnpj_epe, a.cnpj_epe is not null and a.titular_cnpj is not null and a.cnpj_epe <> a.titular_cnpj as titular_difere,
    a.contratos_possiveis, a.siget_linha,
    case when cur.contrato is not null then 'curadoria #' || cast(cur.decisao_id as varchar) || ' (' || cur.responsavel || ')' end as evidencia_curadoria
from agreg a full join cur using (linha_id)
  );
