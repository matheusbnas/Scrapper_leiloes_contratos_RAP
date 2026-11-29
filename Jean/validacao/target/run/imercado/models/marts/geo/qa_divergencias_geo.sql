
    

    create  table
      "armazem_validacao"."marts"."qa_divergencias_geo__dbt_tmp"
  
    
    as (
      -- Lacunas da identidade das concessionárias do WebMap EPE, com arquivo, localizador e onde buscar.
with i as (select * from "armazem_validacao"."intermediate"."int_epe__identidade_concessionaria"),
km as (select concessionaria_epe, round(sum(extensao_km), 1) as km, min(localizador) as localizador
       from "armazem_validacao"."marts"."fct_linha_transmissao_geo" group by 1)
select i.concessionaria_epe as objeto, 'identidade_concessionaria' as atributo,
       case when coalesce(k.km, 0) >= 100 then 'media' else 'baixa' end as severidade,
       case i.metodo_identidade when 'ambiguo' then 'Concessionária da EPE casa com mais de um CNPJ: não ligada' when 'conflito' then 'Métodos de identidade apontam CNPJs diferentes: não ligada'
            else 'Concessionária da EPE sem CNPJ identificado (sigla e razão social não constam no SIGET/Polímero)' end as descricao,
       i.concessionaria_epe || ' (' || cast(i.feicoes as varchar) || ' feições, ' || coalesce(cast(k.km as varchar), '0') || ' km)' as valor_a,
       'EPE_WEBMAP' as fonte_a, (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'EPE_WEBMAP') as arquivo_a,
       coalesce(k.localizador, 'camadas de subestações') || ', atributo Concession' as localizador_a,
       i.cnpjs_ambiguos as valor_b, 'SIGET_CONTRATO_AGENTE' as fonte_b, (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'SIGET_CONTRATO_AGENTE') as arquivo_b,
       'coluna SigAgente / NumCNPJ' as localizador_b,
       'Identificar o CNPJ (SIGET, Polímero, cadastro de agentes ANEEL) e registrar em seeds/ref_epe_concessionarias.csv com justificativa' as onde_buscar
from i left join km k using (concessionaria_epe)
where i.metodo_identidade in ('sem_identidade', 'ambiguo', 'conflito')
union all
select c.linha_id, 'linha_contrato', 'baixa', 'Linha da EPE casa com mais de um contrato do SIGET (mesmo par de subestações e tensão): não ligada',
       c.linha_epe, 'EPE_WEBMAP', (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'EPE_WEBMAP'), c.localizador_epe,
       c.contratos_possiveis, 'SIGET_LT_MODULO', c.arquivo_siget, 'módulos de LT com o mesmo par de SEs',
       'Conferir circuito e extensão no SIGET e registrar a ligação na curadoria (tipo linha_contrato)'
from "armazem_validacao"."marts"."fct_linha_contrato" c where c.forca = 'ambiguo'
union all
select i.concessionaria_epe, 'identidade_concessionaria', 'informativa',
       'Métodos de identidade discordantes (vale o mais forte): ' || i.metodos_discordantes,
       i.concessionaria_epe, 'EPE_WEBMAP', (select caminho from '../dados/landing/_fontes.parquet' where fonte_id = 'EPE_WEBMAP'), 'atributo Concession',
       i.metodo_identidade || ':' || i.cnpj, null, null, null,
       'Conferir e, se necessário, fixar em seeds/ref_epe_concessionarias.csv'
from i where i.metodos_discordantes is not null and i.metodo_identidade = 'curado'
    );
    
  