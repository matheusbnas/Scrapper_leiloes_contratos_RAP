
    

    create  table
      "armazem_validacao"."marts"."fct_cadeia_leilao__dbt_tmp"
  
    
    as (
      -- Cadeia completa de cada lote arrematado: leilão -> lote -> vencedor declarado (identidade) -> contrato ->
-- titular atual (SIGET) -> grupo econômico atual, com o elo que falta, a causa e a ação para fechar o vínculo.
--
-- Fontes dos elos (nenhum por semelhança de nome livre):
--   lote -> contrato     : citação do Anexo do lote no contrato assinado (fct_lote_contrato_setor)
--   vencedor -> CNPJ      : curadoria 'vencedor_lote' > candidato por razão social exata > composição declarada
--                           > termo do grupo (fct_vencedor_candidato; candidatos não são fatos)
--   contrato -> titular   : SIGET (titular atual); titular -> grupo: Polímero + âncoras (ADR-015)
-- "Grupo no leilão" = grupo do vencedor no momento do leilão (curadoria/candidato); quando só se conhece pelo
-- contrato, usa-se o grupo do titular atual e isso fica explícito (pode ter mudado por venda/transferência).
with lote as (
    select * from "armazem_validacao"."marts"."fct_lote_leilao" where situacao_lote = 'arrematado'
),
cur as (select chave as lote_chave, valor as cnpj, decisao_id, responsavel, justificativa
        from "armazem_validacao"."staging"."stg_curadoria__identidade" where tipo = 'vencedor_lote'),
cand as (
    select lote_chave, forca, metodo, cnpj_candidato, grupo_candidato
    from "armazem_validacao"."marts"."fct_vencedor_candidato"
    qualify row_number() over (partition by lote_chave order by forca, (cnpj_candidato is null), cnpj_candidato) = 1
),
cand_n as (select lote_chave, count(distinct coalesce(cnpj_candidato, grupo_candidato)) as candidatos
           from "armazem_validacao"."marts"."fct_vencedor_candidato" group by 1),
grupo_cnpj as (select agente_cnpj as cnpj, grupo_controle from "armazem_validacao"."intermediate"."int_grupos__grupo_atual_agente"),
lc as (select * from "armazem_validacao"."marts"."fct_lote_contrato_setor"
       qualify row_number() over (partition by lote_chave order by (base_evidencia = 'contrato_e_vencedor') desc, contrato) = 1),
km as (select contrato, round(sum(km_epe), 1) as km_lt from "armazem_validacao"."marts"."fct_linha_contrato" where forca <> 'ambiguo' group by 1),
ligados as (select distinct contrato from "armazem_validacao"."marts"."fct_lote_contrato_setor"),
-- contrato provável para lote sem citação: titular = CNPJ candidato do vencedor (ou do mesmo grupo),
-- assinado até 36 meses após o leilão e ainda sem lote ligado
provavel as (
    select l.lote_chave, string_agg(d.contrato || ' (' || d.titular_sigla_aneel || ', ' || cast(d.data_assinatura as varchar) || ')', '; '
                                   order by d.data_assinatura) as contratos_provaveis
    from lote l
    join cand c using (lote_chave)
    join "armazem_validacao"."marts"."dim_contrato_transmissao" d
      on (d.titular_cnpj = c.cnpj_candidato or (c.grupo_candidato is not null and d.grupo_controle like '%' || c.grupo_candidato || '%'))
     and d.data_assinatura between l.data_leilao and l.data_leilao + interval 36 month
    where d.contrato not in (select contrato from ligados)
    group by 1
),
base as (
    select
        l.lote_chave, l.leilao_codigo, l.data_leilao, year(l.data_leilao) as ano_leilao, l.lote, l.empreendimento, l.uf_principal,
        l.extensao_km as extensao_lote_km, l.rap_teto_brl, l.rap_vencedora_brl, l.desagio_pct, l.investimento_previsto_brl,
        l.vencedor_declarado, l.vencedor_sessao, l.rap_vencedora_sessao_brl, l.etapa_resultado, l.explicacao_etapas,
        coalesce(cur.cnpj, c.cnpj_candidato)                                       as vencedor_cnpj,
        case when cur.cnpj is not null then 'curado' when c.metodo is not null then c.metodo end as metodo_vencedor,
        coalesce(gcur.grupo_controle, c.grupo_candidato)                           as grupo_vencedor_candidato,
        coalesce(n.candidatos, 0)                                                  as candidatos_vencedor,
        lc.contrato, lc.base_evidencia as base_lote_contrato, lc.documento_evidencia as documento_lote_contrato,
        d.titular_sigla_aneel, d.titular_cnpj, d.data_assinatura, d.data_termino, d.rap_siget_mm as rap_atual_contrato_mm,
        d.grupo_controle as grupo_titular_atual, d.nome_comercial_taesa, km.km_lt, p.contratos_provaveis,
        l.fonte_resultado, l.aneel_linha
    from lote l
    left join cur using (lote_chave)
    left join grupo_cnpj gcur on gcur.cnpj = cur.cnpj
    left join cand c using (lote_chave)
    left join cand_n n using (lote_chave)
    left join lc using (lote_chave)
    left join "armazem_validacao"."marts"."dim_contrato_transmissao" d on d.contrato = lc.contrato
    left join km on km.contrato = lc.contrato
    left join provavel p using (lote_chave)
)
select b.*,
    case when b.grupo_vencedor_candidato is not null then b.grupo_vencedor_candidato
         when b.grupo_titular_atual is not null and b.grupo_titular_atual not like '(%' then b.grupo_titular_atual end as grupo_no_leilao,
    case when b.metodo_vencedor = 'curado' then 'curadoria do vencedor'
         when b.grupo_vencedor_candidato is not null then 'identidade candidata do vencedor (' || b.metodo_vencedor || ')'
         when b.grupo_titular_atual is not null and b.grupo_titular_atual not like '(%' then 'grupo atual do titular do contrato (pode ter mudado)'
    end as fonte_grupo_no_leilao,
    case
        when b.contrato is null and b.data_leilao >= current_date - interval 12 month then 'aguardando_contrato'
        when b.contrato is null then 'sem_contrato'
        when b.grupo_titular_atual is null or b.grupo_titular_atual like '(%' then 'sem_grupo'
        else 'completo'
    end as situacao_vinculo,
    case
        when b.contrato is null and b.data_leilao >= current_date - interval 12 month then 'Leilão recente: contrato ainda não assinado'
        when b.contrato is null and b.contratos_provaveis is not null then 'Lote sem contrato confirmado'
        when b.contrato is null and b.ano_leilao < 2000 then 'Lote anterior à base documental'
        when b.contrato is null and b.vencedor_cnpj is null and b.grupo_vencedor_candidato is not null then 'Lote sem contrato; vencedor só pelo grupo'
        when b.contrato is null and b.vencedor_cnpj is null then 'Lote sem contrato e vencedor sem CNPJ'
        when b.contrato is null then 'Lote sem contrato localizado'
        when b.grupo_titular_atual is null or b.grupo_titular_atual like '(%' then 'Titular do contrato sem grupo econômico'
        when b.grupo_vencedor_candidato is not null and b.grupo_titular_atual not like '%' || b.grupo_vencedor_candidato || '%'
             then 'Controle mudou desde o leilão'
    end as elo_faltante,
    case
        when b.contrato is null and b.data_leilao >= current_date - interval 12 month
             then 'Leilão de ' || cast(b.data_leilao as varchar) || ': a assinatura do contrato costuma ocorrer meses depois. Rodar a coleta de contratos periodicamente.'
        when b.contrato is null and b.etapa_resultado = 'adjudicado_a_outro_classificado'
             then b.explicacao_etapas || ' Procure o contrato da SPE do adjudicatário (listagem ANEEL) e registre-o neste lote (curadoria contrato_lote).'
        when b.contrato is null and b.contratos_provaveis is not null
             then 'O titular de ' || b.contratos_provaveis || ' é o vencedor (ou do mesmo grupo) e assinou depois do leilão, mas o contrato não cita o lote '
                  || '(sem PDF, citação ilegível ou só por OCR). Confirmar no contrato (cláusula do objeto) e registrar.'
        when b.contrato is null and b.ano_leilao < 2000 then 'Leilão de 1999 sem contrato digital na listagem ANEEL.'
        when b.contrato is null and b.vencedor_cnpj is null and b.grupo_vencedor_candidato is not null
             then 'O nome do vencedor indica o grupo ' || b.grupo_vencedor_candidato || ', mas não há empresa com CNPJ nem contrato que cite o lote. '
                  || 'Identificar a SPE titular (listagem ANEEL pelo empreendimento) e registrar o vencedor na curadoria.'
        when b.contrato is null and b.vencedor_cnpj is null
             then 'O nome do vencedor (' || coalesce(b.vencedor_declarado, '?') || ') não casa com nenhuma empresa com CNPJ e nenhum contrato cita o lote. '
                  || 'Identificar o vencedor (consórcio: ata da sessão; SPE: quadro de sócios) e registrar na curadoria (vencedor_lote).'
        when b.contrato is null
             then 'Vencedor com CNPJ candidato, mas nenhum contrato dele cita o lote nem foi assinado até 36 meses após o leilão. '
                  || 'Verificar se o contrato foi assinado por uma SPE nova (buscar na listagem ANEEL pelo empreendimento) ou se houve desistência.'
        when b.grupo_titular_atual is null or b.grupo_titular_atual like '(%'
             then 'Contrato ' || b.contrato || ' ligado, mas o titular ' || coalesce(b.titular_sigla_aneel, '?') || ' não chega a um grupo. '
                  || 'Resolver em Inconsistências > Titular sem grupo econômico.'
        when b.grupo_vencedor_candidato is not null and b.grupo_titular_atual not like '%' || b.grupo_vencedor_candidato || '%'
             then 'Venceu como ' || b.grupo_vencedor_candidato || '; hoje o titular é do grupo ' || b.grupo_titular_atual
                  || '. Normal após venda de ativos; confirmar se a identidade candidata do vencedor está certa.'
    end as acao
from base b
    );
    
  