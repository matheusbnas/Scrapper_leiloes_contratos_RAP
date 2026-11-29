
    

    create  table
      "armazem_validacao"."marts"."fct_linha_contrato__dbt_tmp"
  
    
    as (
      -- Linha (EPE) -> contrato (SIGET) -> lote de leilão de origem (quando o contrato tem lote ligado por evidência).
select l.linha_id, g.nome as linha_epe, g.tensao_kv, l.contrato, l.forca, l.ide_mdl, l.nome_lt_siget, l.km_epe, l.km_siget,
       l.extensao_confere, l.titular_cnpj, d.titular_sigla_aneel, d.grupo_controle as grupo_titular, l.cnpj_epe, l.titular_difere,
       d.data_assinatura as contrato_assinatura, d.data_termino as contrato_termino, d.empreendimento as contrato_empreendimento,
       d.nome_comercial_taesa as concessao_taesa, d.rap_siget_mm as rap_contrato_mm,
       lc.lote_chave, lc.leilao_codigo, lc.data_leilao, lc.vencedor_declarado as vencedor_lote, lc.rap_vencedora_lote_brl,
       lc.base_evidencia as base_evidencia_lote, lc.documento_evidencia as documento_lote,
       l.contratos_possiveis, l.evidencia_curadoria,
       (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'SIGET_LT_MODULO') as arquivo_siget, 'linha ' || cast(l.siget_linha as varchar) as localizador_siget,
       g.localizador as localizador_epe
from "armazem_validacao"."intermediate"."int_epe__linha_contrato" l
join "armazem_validacao"."marts"."fct_linha_transmissao_geo" g using (linha_id)
left join "armazem_validacao"."marts"."dim_contrato_transmissao" d on d.contrato = l.contrato
left join "armazem_validacao"."marts"."fct_lote_contrato_setor" lc on lc.contrato = l.contrato
    );
    
  