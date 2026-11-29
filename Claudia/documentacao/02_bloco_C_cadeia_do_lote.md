# 02 — Bloco C: Cadeia do lote (leilão → contrato → titular)

**Tarefas:** T0587–T0647 (61). **Chave (`objeto_exato`):** `lote_chave` + vencedor declarado, ex. `001/2020#10 — CONSÓRCIO BRE 6`. **Prioridade:** P2. `fonte_a` e `fonte_b` vêm vazias; o dado está em `recortes_exatos` do JSON.

## O que a tarefa pede
O lote de um leilão foi arrematado por um vencedor declarado (muitas vezes um consórcio, sem CNPJ). O lote virou um **contrato**, cujo **titular** não chega a um grupo. A análise fecha a cadeia **leilão → contrato → titular → grupo** com prova.

## Duas situações (`elo_faltante` em `fct_cadeia_leilao`)
| Situação | Tarefas | Tratamento |
|---|---|---|
| `sem_grupo`: "Titular do contrato sem grupo econômico" | 59 | resolver o titular (CNPJ) como no bloco A; o vínculo do lote já está ligado ao contrato |
| `sem_contrato`: "Lote sem contrato; vencedor só pelo grupo" | 2 (**T0616**, **T0622**) | não há CNPJ titular; vencedor ELETROSUL (004/2014#1) e EDP TRADING (005/2015#B3:07). Identificar manualmente (humano) |

Variante de chave: T0643 (`013/2015-1#12`) tem sufixo diferente; confirmar o lote antes de seguir.

## Onde está cada informação (JSON `recortes_exatos`)
| Tabela | Serve para |
|---|---|
| `fct_cadeia_leilao` | visão do elo: vencedor declarado, contrato, `titular_cnpj`, `grupo_titular_atual`, `situacao_vinculo`, `elo_faltante` |
| `fct_lote_comparacao_oficial` | conferência ANEEL × B3 do vencedor e das RAPs (`conferencia`, `vencedor_aneel`, `vencedor_b3`, URL oficial do resultado) |
| `fct_lote_contrato_setor` | por que o lote foi ligado ao contrato (`trecho_origem_leilao`, `base_evidencia`, `vencedor_confirma`) |
| `fct_lance_leilao` | lances do lote e o lance vencedor |
| `fct_lote_leilao` | dados do lote e checagens (`chk_*`) |

## Passo a passo
1. Ler a linha de `fct_cadeia_leilao`: confirmar o **contrato** e o `titular_cnpj` (ex.: lote 001/2020#10 → contrato 008/2021 → BRE 4, CNPJ 41018598000123).
2. Conferir o vínculo: `vencedor_confirma` em `fct_lote_contrato_setor`. Se for `False`, o nome do vencedor do leilão não bate com o titular do contrato: **registrar como ponto de atenção**, não forçar o vínculo.
3. Resolver o **titular como CNPJ** (Polímero e, se preciso, SIGET/CEDOC), igual ao bloco A. Reaproveitar a conclusão das tarefas A/D do mesmo CNPJ.
4. Fontes de apoio do bloco C: resultado oficial do leilão (`leilao.aneel.gov.br`, endpoints `DadosLeilao` e `EditalDocumento/DownloadMidia`) e o edital. Citar a URL de `url_resultado_oficial` quando usada.
5. Registrar evidências (arquivo, SHA256, localizador) e decisão (ver `07`, `08`).

## Cuidados
- Consórcio não tem CNPJ no dado (`vencedor_cnpj` = None): **não** inferir CNPJ pelo nome.
- O vencedor do leilão pode ser diferente do titular atual (transferência). Isso é informação, não erro.
- A conclusão do lote **depende** da conclusão do titular: fechar o CNPJ primeiro.

## Critério de entrega
Igual ao bloco A, com a cadeia completa do lote (leilão, contrato, titular, grupo) ou o elo que falta e a próxima fonte necessária.
