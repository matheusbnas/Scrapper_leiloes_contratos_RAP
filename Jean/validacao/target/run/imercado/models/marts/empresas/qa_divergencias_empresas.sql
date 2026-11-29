
    

    create  table
      "armazem_validacao"."marts"."qa_divergencias_empresas__dbt_tmp"
  
    
    as (
      -- Alertas e lacunas sobre empresas: titular de contrato inativo na Receita, titular sem cadastro coletado e
-- titular sem grupo com participação >= 50% declarada no FRE (somente alerta; base Polímero).
with d as (select * from "armazem_validacao"."marts"."dim_empresa_setor")
select d.cnpj as objeto, 'situacao_cadastral' as atributo, 'alta' as severidade,
       'Titular de contrato de transmissão com situação cadastral diferente de ATIVA na Receita' as descricao,
       d.situacao_cadastral || coalesce(' (' || d.motivo_situacao || ')', '') as valor_a, 'RECEITA_CNPJ' as fonte_a,
       d.arquivo_receita as arquivo_a, 'descricao_situacao_cadastral' as localizador_a,
       cast(d.contratos_titular as varchar) || ' contrato(s)' as valor_b, 'SIGET_CONTRATO_AGENTE' as fonte_b,
       (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'SIGET_CONTRATO_AGENTE') as arquivo_b, 'NumCNPJ = ' || d.cnpj as localizador_b,
       'Verificar transferência de titularidade (REA/despacho de anuência) e atualização do SIGET' as onde_buscar
from d where d.contratos_titular > 0 and d.tem_cadastro_receita and d.situacao_cadastral <> 'ATIVA'
union all
select d.cnpj, 'cadastro_receita', 'baixa', 'Titular de contrato sem cadastro da Receita coletado',
       d.cnpj, 'SIGET_CONTRATO_AGENTE', (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'SIGET_CONTRATO_AGENTE'), 'NumCNPJ = ' || d.cnpj,
       null, null, null, null, 'imercado coletar cnpj (BrasilAPI / Minha Receita)'
from d where d.contratos_titular > 0 and not d.tem_cadastro_receita
union all
select p.investida_cnpj, 'grupo_economico_cvm', 'baixa',
       'inconsistencia cvm e polimero: FRE declara participação >= 50% em titular sem grupo identificado no Polímero',
       p.investidora || ' (' || p.investidora_cnpj || ') declara ' || cast(p.pct_participacao as varchar) || '%',
       'CVM_FRE', split_part(p.arquivo, '!', 1), split_part(p.arquivo, '!', 2) || ', ' || p.localizador,
       p.investida, 'ANEEL_POLIMERO', null, null,
       'Apenas alerta informativo; Polímero permanece como fonte base. Não atribuir grupo com base somente no FRE.'
from "armazem_validacao"."marts"."fct_participacao_declarada_cvm" p
where p.pct_participacao >= 50
  and p.investida_cnpj in (select titular_cnpj from "armazem_validacao"."marts"."dim_contrato_transmissao")
  and coalesce(p.grupo_da_investida, '(sem grupo identificado)') in ('(sem grupo identificado)')
    );
    
  