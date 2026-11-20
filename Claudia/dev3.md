# dev3.md — Guia de engenharia de dados da Dev3

Regras e contrato de dados em `CLAUDE.md`. Aqui: fluxo, ritmo, divisão humano × máquina e conferência.

## 1. Cartões e relato (comentar NO CARTÃO; In Progress ao começar, Done após relatar)
| Cartão | Janela | Relato | Escopo | Meta |
|---|---|---|---|---|
| CLAUDIA 1 | 09:30–12:00 | 12:00 | informativos T0704–T0715 + CNPJs T0648–T0677 | 12 + 30 |
| CLAUDIA 2 | 13:00–15:30 | 15:30 | T0678–T0703 + 4 de T0367–T0564; pendências da manhã primeiro | 30 |
| CLAUDIA 3 | 15:30–17:30 | 17:30 final | restantes de T0367–T0564, T0566, T0567; conferir cadeia do lote; compactar Dev3 | 30 + 2 |

Formato: `Feito: X concluídas c/ evidência | Y não comprovadas | Z informativas | W em pesquisa (IDs) · Dificuldades · Próximo passo`. Final: total por status, % de 220, bloqueios e o que fica para amanhã.

## 2. Informativo (T0704–T0715)
Alerta "FRE declara ≥50% em titular sem grupo no Polímero". Não prova controle nem conflito. Ação: manter Informativo, Polímero como base, não atribuir grupo. Preenchidas: executor_nome, data_inicio, data_conclusao, resultado_verificado, decisao_tomada, por_que_decidiu. Conferência feita contra `dados/Txxxx.json` (objeto, valor_a, valor_b, CNPJ no recorte, percentual ≥50).

## 3. Não informativos (208) — abordagem por CNPJ
1. **Mapa (feito em 2026-11-16, só leitura):** CNPJ extraído de cada `dados/Txxxx.json` e tarefas agrupadas por CNPJ → `fila_por_cnpj.csv` (fora do pacote). Resultado: **87 CNPJs únicos**, 204 das 208 tarefas de investigação cobertas (A 89, C 59, D 56). Cartões: 30 / 26 / 31 CNPJs.
   - **Fora do mapa:** T0616 (lote 004/2014#1, vencedor ELETROSUL) e T0622 (lote 005/2015#B3:07, vencedor EDP TRADING) são lotes de leilão sem CNPJ no dado → identificar manualmente. T0566/T0567 são completude, não por CNPJ.
   - **Combinações:** 41 CNPJs aparecem em A+C+D, 18 em A+C, 15 em A+D e 13 só em A; no máximo 4 tarefas por CNPJ.
   - **Exemplos de tarefas que fecham juntas:** HORIZON ES (04705039000165): A T0481 + C T0646 + D T0648 · BRE 2 (31188415000164): A T0367 + C T0611 · PPTE (07081291000139): A T0534 + D T0649 · BRE (29774616000100): só A T0375 · NARANDIBA (10337920000153): 3 tarefas no bloco A (T0420, T0449, T0523) e também o informativo T0705.
2. **Coleta (feita em 2026-11-16):** Polímero baixado uma vez e filtrado pelos 87 CNPJs; original em `evidencias/_compartilhado/` (SHA256 `a9eb9431…108a24`), 204 buscas em `buscas.csv`, 168 evidências em `evidencias.csv`, 204 tarefas em "Em pesquisa". Resultado: 63 CNPJs constam no Polímero e 24 não constam. Nenhuma decisão registrada. Detalhes e lista de atenção humana no `CLAUDE.md` (seção ATENÇÃO DA CLÁUDIA). Bloqueio/CAPTCHA → parar e avisar.
3. **Lotes de ~10 CNPJs:** a máquina mostra o que o Polímero declara (sócios, %, controlador final, período) → **a Cláudia decide** grupo/papel ou "Não comprovado" → a máquina grava `tarefas`/`evidencias`/`decisoes` e replica nas tarefas do mesmo CNPJ.
4. **Fechamento:** T0566/T0567, conferir cadeia do lote (T0587–T0647), relato final, regenerar `manifesto_entrega.csv`, compactar Dev3.

## 4. Salvaguardas anti-perda
Backup (`Dev3_ORIGINAL`) · regravar sem alterar deve dar arquivo idêntico (byte a byte) antes de editar · só colunas preenchíveis mudam · comparação célula a célula com o original após cada gravação · buscas/evidências/decisões só crescem · nada de apagar ou renumerar tarefas.

## 5. Validador (antes de cada relato e da entrega)
220 linhas e IDs T0367..T0715 sem duplicata · imutáveis iguais ao original · ids em `ids_evidencias`/`ids_decisoes` existem nos CSVs · `arquivo_relativo` existe e SHA256 confere · status ≠ "A iniciar" tem executor e data · "Concluída com evidência" tem ≥1 evidência · "Não comprovado" tem ≥1 busca · CNPJs com 14 dígitos · manifesto regenerado por último.

## 6. Como revisar o trabalho da máquina
Importar `tarefas.csv` e `Dev3_ORIGINAL/tarefas.csv` no Sheets (separador `;`, sem converter texto em número) e comparar. Abrir `dados/Txxxx.html` e conferir os valores escritos em `resultado_verificado`.

## 6b. Lote 2 (T0658–T0677)
Preparado para revisão em 2026-11-16, sem decisão: `rascunho_lote2_T0658-T0677.md`, `revisao_lote2.csv`, 57 tarefas marcadas "PARA REVISÃO HUMANA" em `impedimento_proximo_passo`. A Cláudia decide grupo/papel/controle final ou "Não comprovado" por CNPJ e preenche a autoconferência. Gerado antes da aprovação do Jean ao lote 1 (pedido da Cláudia): se ele mudar o critério, regenerar com `scripts/gera_lote2.py`.

## 6c. Estado atual (2026-11-16, 18h) e plano em duas fases
Fase 1: escanear todos os 87 CNPJs (coleta, evidência com link direto, rascunho e flags), sem decidir. Fase 2: voltar ao `MANUAL.md` passo a passo; a Cláudia decide entre as evidências registradas. Feito: coleta dos 87, informativos com evidência, lotes 1 e 2 (30 CNPJs, T0648–T0677) prontos para revisão. Lote 3 (T0678–T0697, 20 CNPJs) também preparado (`rascunho_lote3_T0678-T0697.md`, `revisao_lote3.csv`, 55 tarefas marcadas). Total escaneado com rascunho: 50 CNPJs. Próximo: os 37 CNPJs restantes (e T0566/T0567/T0616/T0622) quando a Cláudia der o ok. O detalhe do que falta por tarefa está no `CLAUDE.md`, seção "ESTADO ATUAL E O QUE FALTA".

## 7. Pendências
Itens de atenção humana do `CLAUDE.md` (24 CNPJs ausentes, 5 declarações antigas, 4 CNPJs com vários blocos, T0616/T0622, cadeia dos 63) · lotes · `autoconferencia` dos 12 informativos · decisões opcionais em `decisoes.csv` para os informativos · horário do relato do CLAUDIA 1 (título diz 15:00, corpo diz 12:00; assumido 12:00).

## 10. Metodologia por seção
Pasta `documentacao/` (README, 00 visão geral, 01 bloco A, 02 bloco C, 03 bloco D, 04 bloco E, 05 completude, 06 fontes e Polímero, 07 registro e evidências, 08 decisão e conclusão, `metodologia.yaml`). Jean é o sênior e aprova os pontos marcados **[PENDENTE JEAN]**: critério de controlador, lista de grupos cadastrados (não está no pacote), controle compartilhado 50/50, evidência compartilhada, anomalias do dado e modelos de redação. Pendência nova na lista de arquivos faltantes: nº 13, lista de grupos cadastrados.

## 9. Doc do Jean e arquivos que faltam
Doc para aprovação do lote 1: https://claude.ai/artifact/78oTYxsddCCd1E9D11mLEZ. Aguardar a aprovação do Jean antes de aplicar o método aos outros 77 CNPJs. A tabela dos 12 arquivos que ainda faltam para visualização e análise humana (planilha de decisão, árvore HTML, resumo do topo da cadeia, nomes divergentes, histórico por período, documentos dos 24 ausentes, CNPJ de T0616/T0622, exemplos de conclusão, dicionário no repo, exportação do Sheets, validador, manifesto) está no `CLAUDE.md` e deve ser mantida igual nos dois arquivos. Observação: a pasta Dev2 não existe mais; não há exemplos de redação de conclusão no pacote. O `rascunho_lote1_T0648-T0657.md` foi refeito pelo pai de cada linha.

## 8. Atenção humana: quem faz o quê
Ver `CLAUDE.md`, seção **ATENÇÃO DA CLÁUDIA**, com a lista exata de CNPJs/tarefas e as listas PODE / NÃO PODE para Claude e para o dev. Regra de ouro: Claude coleta, registra o mecânico e propõe; **a Cláudia decide e atesta**. Desvio do LEIA.txt (evidência compartilhada) corrigido: recorte por tarefa em `evidencias/Txxxx/`; o parquet completo fica em `evidencias/_compartilhado/` como fonte.
