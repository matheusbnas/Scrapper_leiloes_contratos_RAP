# documentacao/ — Metodologia de análise documental da Dev3

Objetivo: qualquer pessoa (ou o Claude) executa qualquer tarefa da Dev3 do mesmo jeito, com a mesma evidência e sem perder dado. Esta pasta explica **como analisar** cada seção. As regras gerais e o estado do trabalho ficam em `../CLAUDE.md` e `../dev3.md`; o manual oficial é `../MANUAL.md`.

**Status:** metodologia derivada do `MANUAL.md`, do texto das 220 tarefas, dos JSONs de `dados/` e do dicionário do Polímero. Os pontos marcados **[PENDENTE JEAN]** são propostas que ainda não foram aprovadas.

## Mapa das seções do projeto
| Arquivo | Seção | Tarefas | Chave | Tipo |
|---|---|---|---|---|
| `00_visao_geral.md` | Fluxo comum, estados, unidade de trabalho | todas | CNPJ titular | — |
| `01_bloco_A_titular_sem_grupo_por_contrato.md` | A — Titular sem grupo econômico | T0367–T0564 (89) | contrato | Investigar e resolver |
| `02_bloco_C_cadeia_do_lote.md` | C — Cadeia do lote (leilão → contrato → titular) | T0587–T0647 (61) | lote do leilão | Investigar e resolver |
| `03_bloco_D_titular_sem_grupo_por_cnpj.md` | D — Titular sem grupo, por CNPJ | T0648–T0703 (56) | CNPJ | Investigar e resolver |
| `04_bloco_E_informativos_cvm_polimero.md` | E — Alertas CVM × Polímero | T0704–T0715 (12) | CNPJ | Somente informativo |
| `05_completude_T0566_T0567.md` | Completude de colunas | T0566, T0567 (2) | tabela.coluna | Investigar e resolver |
| `06_fontes_e_polimero.md` | Como ler o Polímero e as outras fontes | — | — | referência |
| `07_registro_e_evidencias.md` | Como preencher os CSVs, IDs, SHA256 | — | — | referência |
| `08_decisao_e_conclusao.md` | Quando concluir, "Não comprovado", redação | — | — | referência |
| `metodologia.yaml` | Versão de máquina de tudo isto | — | — | máquina |

(T0565 e T0568–T0586 não existem. Total: 89 + 61 + 56 + 12 + 2 = 220.)

## Como usar
1. Leia `00_visao_geral.md`.
2. Para a tarefa que vai fazer, abra o arquivo da sua seção.
3. Use `06` para ler o dado e `07` para registrar. Use `08` para concluir.
4. Em dúvida, vale o `MANUAL.md`. Se esta pasta contradisser o manual, o manual vence e a contradição deve ser registrada em `../CLAUDE.md`.

## Manutenção (Claude e dev)
Quando a metodologia mudar (decisão do Jean, novo achado), atualizar o arquivo da seção **e** `metodologia.yaml` **e** a lista de pendências em `../CLAUDE.md` e `../dev3.md`. Nenhuma decisão fica só na conversa.
