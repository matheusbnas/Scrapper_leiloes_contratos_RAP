
  
  create view "armazem_validacao"."intermediate"."int_epe__identidade_concessionaria__dbt_tmp" as (
    -- Identidade (CNPJ) da concessionária declarada pela EPE. A EPE não publica CNPJ nem contrato: o texto
-- "SIGLA - Razão social" é casado com identificadores declarados à ANEEL, em ordem de força:
--   1. curado               seeds/ref_epe_concessionarias.csv (com justificativa e evidência)
--   2. sigla_siget          sigla idêntica à sigla do agente titular no SIGET (CNPJ único)
--   3. razao_listagem_aneel razão social idêntica (nome_empresa_chave) à concessionária que a listagem ANEEL
--                           de contratos dá para um contrato cujo titular (CNPJ) está no SIGET
--   4. razao_polimero       razão social idêntica a um nome declarado pelo próprio agente no Polímero, em
--                           qualquer período (cobre mudanças de nome com o mesmo CNPJ: CHESF -> AXIA Nordeste)
--   5. sigla_normalizada    sigla igual à do SIGET ignorando espaços, hífens e acentos (CNPJ único)
-- Textos tentados para a razão social: a parte depois do último " - ", depois do primeiro " - ", a parte
-- antes do primeiro " - " e o texto inteiro (a EPE grava nos dois sentidos e às vezes só a razão).
-- Mais de um CNPJ no método decisivo = ambíguo (não liga). Nenhum = sem identidade (fila de curadoria).
with conc as (
    select concessionaria_epe, any_value(sigla_epe) as sigla_epe, any_value(razao_social_epe) as razao_social_epe,
           count(*) as feicoes
    from (select concessionaria_epe, sigla_epe, razao_social_epe from "armazem_validacao"."staging"."stg_epe__linhas"
          union all
          select concessionaria_epe, sigla_epe, razao_social_epe from "armazem_validacao"."staging"."stg_epe__subestacoes")
    where concessionaria_epe is not null
    group by 1
),
textos as (
    select distinct concessionaria_epe, trim(regexp_replace(regexp_replace(' ' || trim(regexp_replace(upper(strip_accents(coalesce(cast(t as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) || ' ',
        ' (S A|SA|S A S|LTDA|EIRELI|ME|CIA|COMPANHIA|DE|DA|DO|DAS|DOS|E|EM) ', ' ', 'g'), '\s+', ' ', 'g')) as chave
    from conc, unnest([razao_social_epe,
                       trim(regexp_replace(concessionaria_epe, '^[^-]+ - ', '')),
                       trim(split_part(concessionaria_epe, ' - ', 1)),
                       concessionaria_epe]) as u(t)
    where t is not null and length(trim(regexp_replace(regexp_replace(' ' || trim(regexp_replace(upper(strip_accents(coalesce(cast(t as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) || ' ',
        ' (S A|SA|S A S|LTDA|EIRELI|ME|CIA|COMPANHIA|DE|DA|DO|DAS|DOS|E|EM) ', ' ', 'g'), '\s+', ' ', 'g'))) >= 8
),
siget as (select distinct sigla_agente, cnpj, linha_fonte from "armazem_validacao"."staging"."stg_siget__contratos" where cnpj is not null),
listagem as (
    select distinct d.titular_cnpj as cnpj, d.contrato,
           trim(regexp_replace(d.concessionaria_lista_aneel, '^[^-]+ - ', '')) as razao
    from "armazem_validacao"."marts"."dim_contrato_transmissao" d where d.concessionaria_lista_aneel is not null and d.titular_cnpj is not null
),
polimero as (select distinct agente_cnpj as cnpj, agente_nome from "armazem_validacao"."staging"."stg_polimero__cadeias"
             where nivel = 0 and agente_cnpj is not null),
cand as (
    select c.concessionaria_epe, 1 as forca, 'curado' as metodo, r.cnpj, r.justificativa as evidencia
    from conc c join (
        select concessionaria_epe, cnpj, justificativa from "armazem_validacao"."referencia"."ref_epe_concessionarias"
        where concessionaria_epe not in (select chave from "armazem_validacao"."staging"."stg_curadoria__identidade" where tipo = 'concessionaria_epe')
        union all
        select chave, valor, 'curadoria #' || cast(decisao_id as varchar) || ' (' || responsavel || '): ' || justificativa
        from "armazem_validacao"."staging"."stg_curadoria__identidade" where tipo = 'concessionaria_epe'
    ) r on r.concessionaria_epe = c.concessionaria_epe
    union all
    select c.concessionaria_epe, 2, 'sigla_siget', s.cnpj, 'SIGET sigla ' || s.sigla_agente || ' (linha ' || cast(min(s.linha_fonte) as varchar) || ')'
    from conc c join siget s on upper(trim(s.sigla_agente)) = upper(trim(c.sigla_epe))
    group by c.concessionaria_epe, s.cnpj, s.sigla_agente
    union all
    select t.concessionaria_epe, 3, 'razao_listagem_aneel', l.cnpj,
           'Listagem ANEEL: concessionária "' || any_value(l.razao) || '" do contrato ' || min(l.contrato) || ' (titular no SIGET)'
    from textos t join listagem l on trim(regexp_replace(regexp_replace(' ' || trim(regexp_replace(upper(strip_accents(coalesce(cast(l.razao as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) || ' ',
        ' (S A|SA|S A S|LTDA|EIRELI|ME|CIA|COMPANHIA|DE|DA|DO|DAS|DOS|E|EM) ', ' ', 'g'), '\s+', ' ', 'g')) = t.chave
    group by t.concessionaria_epe, l.cnpj
    union all
    select t.concessionaria_epe, 4, 'razao_polimero', p.cnpj, 'Polímero: agente declarado como "' || any_value(p.agente_nome) || '"'
    from textos t join polimero p on trim(regexp_replace(regexp_replace(' ' || trim(regexp_replace(upper(strip_accents(coalesce(cast(p.agente_nome as varchar), ''))), '[^A-Z0-9]+', ' ', 'g')) || ' ',
        ' (S A|SA|S A S|LTDA|EIRELI|ME|CIA|COMPANHIA|DE|DA|DO|DAS|DOS|E|EM) ', ' ', 'g'), '\s+', ' ', 'g')) = t.chave
    group by t.concessionaria_epe, p.cnpj
    union all
    select c.concessionaria_epe, 5, 'sigla_normalizada', s.cnpj, 'SIGET sigla ' || any_value(s.sigla_agente) || ' (normalizada)'
    from conc c join siget s
      on regexp_replace(upper(strip_accents(s.sigla_agente)), '[^A-Z0-9]', '', 'g') = regexp_replace(upper(strip_accents(c.sigla_epe)), '[^A-Z0-9]', '', 'g')
    where length(regexp_replace(c.sigla_epe, '[^A-Za-z0-9]', '', 'g')) >= 3
    group by c.concessionaria_epe, s.cnpj
),
por_metodo as (
    select concessionaria_epe, forca, metodo, count(distinct cnpj) as cnpjs, any_value(cnpj) as cnpj,
           string_agg(distinct evidencia, '; ') as evidencia, string_agg(distinct cnpj, '; ') as cnpjs_lista
    from cand group by 1, 2, 3
),
escolha as (
    -- o método mais forte decide; se ele for ambíguo, a identidade fica em aberto
    select * from por_metodo qualify row_number() over (partition by concessionaria_epe order by forca) = 1
),
discord as (
    select e.concessionaria_epe, string_agg(p.metodo || ':' || p.cnpj, '; ' order by p.forca) as metodos_discordantes
    from escolha e join por_metodo p on p.concessionaria_epe = e.concessionaria_epe and p.cnpjs = 1 and p.cnpj <> e.cnpj
    group by 1
)
-- Métodos automáticos que apontam CNPJs diferentes = conflito: não liga (só a curadoria resolve).
select
    c.concessionaria_epe, c.sigla_epe, c.razao_social_epe, c.feicoes,
    case when e.cnpjs = 1 and (e.metodo = 'curado' or d.metodos_discordantes is null) then e.cnpj end as cnpj,
    case when e.metodo is null then 'sem_identidade' when e.cnpjs > 1 then 'ambiguo'
         when e.metodo <> 'curado' and d.metodos_discordantes is not null then 'conflito' else e.metodo end as metodo_identidade,
    e.evidencia,
    case when e.cnpjs > 1 then e.cnpjs_lista when d.metodos_discordantes is not null then e.metodo || ':' || e.cnpj || '; ' || d.metodos_discordantes end as cnpjs_ambiguos,
    d.metodos_discordantes
from conc c left join escolha e using (concessionaria_epe) left join discord d using (concessionaria_epe)
  );
