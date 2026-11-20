# 07 — Como registrar sem perder rastreabilidade

## Formato dos CSVs (todos)
UTF-8 **com BOM**, delimitador `;`, **todas as células entre aspas**, fim de linha CRLF. Abrir como texto para preservar zeros dos CNPJs. **Não exportar o CSV final direto do Sheets** (ele troca para vírgula e tira o BOM): pedir a conversão ao Claude e comparar com o original.

## Regra de ouro
`buscas.csv`, `evidencias.csv` e `decisoes.csv` **só crescem**. Corrigir = nova linha (nova decisão com `substitui_decisao_id`); nunca apagar. Nunca alterar as colunas iniciais de `tarefas.csv`.

## `buscas.csv` — uma linha por tentativa, inclusive sem resultado
Colunas: `busca_id; numero_tarefa; executor; data_hora_fuso; url_oficial; termos_pesquisados; resultado; erro_ou_impedimento; proxima_tentativa`.
Exemplo real: `B0001 | T0481 | Cláudia Rodrigues (coleta assistida por Claude Code) | 2026-11-16T… | URL do parquet | "CNPJ 04705039000165 em NumCPFCNPJSocio e NumCPFCNPJPaiCadeiaSocietaria…" | "Encontrado: 24 período(s)…"`. Para CNPJ ausente: resultado "Sem ocorrência…" e `proxima_tentativa` com SIGET/CEDOC/CVM.

## `evidencias.csv` — uma linha por documento/trecho usado
Colunas: `evidencia_id; numero_tarefa; fonte_oficial; url_documento; data_coleta; periodo_referencia; arquivo_relativo; sha256; pagina_linha_coluna_no; trecho_relevante; o_que_comprova; limitacoes; executor`.
- ID: `Dev3-Txxxx-Enn` (ex. `Dev3-T0481-E01`).
- Arquivo: `evidencias/Txxxx/E001_nome.ext`. **Desvio atual:** o parquet do Polímero é único e fica em `evidencias/_compartilhado/`, apontado por todas as tarefas **[PENDENTE JEAN]**.
- SHA256 no Windows: `Get-FileHash -Algorithm SHA256 -LiteralPath '.\evidencias\Txxxx\E001_nome.pdf'`; copiar só o hash. Arquivo indisponível: registrar a limitação, **não inventar hash**.
- Localizador: página/linha/coluna ou nó JSON exato (no parquet: intervalo de linhas 0-based do bloco).
- Digitalização: conferir a imagem; OCR isolado não confirma identidade.

## `decisoes.csv` — uma linha por decisão
Colunas: `decisao_id; numero_tarefa; id_origem; data_hora_fuso; executor; situacao; valor_anterior; valor_proposto; unidade; periodo_referencia; decisao; por_que; ids_evidencias; alternativas_descartadas; limitacoes; autoconferencia; substitui_decisao_id`.
- ID: `Dev3-Txxxx-Dnn`. Descrever: o que mudou, com base em quê, por quê; alternativas descartadas; limites.
- **Só a Cláudia decide.** O Claude nunca escreve decisão sem aprovação dela.

## `tarefas.csv` — uma linha por tarefa
Preencher só as colunas preenchíveis: `status_equipe, executor_nome, data_inicio, prazo, resultado_verificado, decisao_tomada, por_que_decidiu, valor_proposto, evidencia_url, evidencia_arquivo, evidencia_sha256, evidencia_localizador, periodo_referencia, data_coleta, ids_relacionados, impedimento_proximo_passo, data_conclusao, ids_evidencias, ids_decisoes, autoconferencia`.
Em tarefas do mesmo CNPJ: `ids_relacionados` lista as irmãs.

## Antes de gravar (Claude e dev)
1. Backup (`Dev3_ORIGINAL` + commit anterior). 2. Regravar sem mudar deve dar arquivo idêntico. 3. Alterar só as colunas permitidas. 4. Comparar célula a célula com o commit anterior. 5. Atualizar `CLAUDE.md` e `dev3.md`.

## `manifesto_entrega.csv`
SHA256 do pacote; **regenerar só no fim**, antes de compactar a Dev3.
