# Dev3 — Empresas e controle societário (CLAUDE.md)

Pacote independente de 220 tarefas (T0367–T0715): verificar grupo econômico e cadeia de controle de titulares de concessões de transmissão, só com fontes oficiais. Base: Polímero/ANEEL. Responsável: Cláudia Rodrigues. Guia completo: `dev3.md`.

## Contrato (máquina)
```yaml
pacote: Dev3
tarefas_total: 220            # 208 "Investigar e resolver" (P2) + 12 "Somente informativo" (P3)
tarefas_csv: {linhas: 220, colunas: 44}
csv: {encoding: utf-8-sig, delimitador: ";", aspas: todas, fim_de_linha: CRLF, ler_como_texto: true}
append_only: [buscas.csv, evidencias.csv, decisoes.csv]
somente_leitura: [dados/, fontes_oficiais.csv, MANUAL.md]
imutaveis_em_tarefas_csv: [numero_tarefa, responsavel, prioridade, tipo_trabalho, objeto_exato, o_que_verificar, por_que_verificar, id_origem, uuid_inconsistencia, fonte_a, valor_a, arquivo_a, localizador_a, url_a, fonte_b, valor_b, arquivo_b, localizador_b, url_b, como_resolver_passo_a_passo, links_oficiais, pesquisar_por, recorte_dados, criterio_entrega]
preenchiveis_em_tarefas_csv: [status_equipe, executor_nome, data_inicio, prazo, resultado_verificado, decisao_tomada, por_que_decidiu, valor_proposto, evidencia_url, evidencia_arquivo, evidencia_sha256, evidencia_localizador, periodo_referencia, data_coleta, ids_relacionados, impedimento_proximo_passo, data_conclusao, ids_evidencias, ids_decisoes, autoconferencia]
estados: ["A iniciar", "Em pesquisa", "Concluída com evidência", "Não comprovado", "Informativo"]
blocos:
  A: {tarefas: T0367-T0564, n: 89, chave: contrato}
  completude: {tarefas: [T0566, T0567]}
  C: {tarefas: T0587-T0647, n: 61, chave: lote, atencao: "T0616 e T0622 sem titular_cnpj no JSON"}
  D: {tarefas: T0648-T0703, n: 56, chave: cnpj}
  E: {tarefas: T0704-T0715, n: 12, estado_final: Informativo}
unidade_de_trabalho: "CNPJ titular: 87 únicos (D ⊂ A, C ⊂ A). Resolver um CNPJ fecha as tarefas dele em A, C e D."
```

## Mapa por CNPJ (gerado em 2026-11-16 a partir de `dados/*.json`; arquivo auxiliar `fila_por_cnpj.csv`, fora do pacote)
```yaml
cnpjs_unicos: 87
cobertura: {tarefas_investigacao: 208, mapeadas: 204, A: 89, C: 59, D: 56}
fora_do_mapa:
  T0616: "lote de leilão 004/2014#1; vencedor ELETROSUL, sem CNPJ no dado → identificar manualmente"
  T0622: "lote de leilão 005/2015#B3:07; vencedor EDP TRADING, sem CNPJ no dado → identificar manualmente"
  T0566_T0567: "completude (papel_controle, titular_cnpj); não são por CNPJ"
cartao_sugerido: {CLAUDIA_1: 30, CLAUDIA_2: 26, CLAUDIA_3: 31}   # cartão 2 completa 30 com 4 CNPJs só do bloco A
combinacao_de_blocos: {A+C+D: 41, A+C: 18, A+D: 15, so_A: 13}
max_tarefas_por_cnpj: 4
colunas_do_arquivo: [titular_cnpj, titular_nome, cartao_sugerido, tarefas_A, tarefas_C, tarefas_D, contratos, total_tarefas]
```
**Exemplos de tarefas que fecham juntas (mesmo CNPJ):**
| CNPJ | Titular | Tarefas | Contrato |
|---|---|---|---|
| 04705039000165 | HORIZON ES | A T0481 · C T0646 · D T0648 | 021/2017 |
| 31188415000164 | BRE 2 | A T0367 · C T0611 | 016/2018 |
| 07081291000139 | PPTE | A T0534 · D T0649 | 009/2005 |
| 29774616000100 | BRE | A T0375 (só A) | 010/2018 |
| 10337920000153 | NARANDIBA | A T0420, T0449, T0523 (3 tarefas no bloco A) | — |

Nota: o titular de NARANDIBA (10337920000153) também aparece no informativo T0705.

## Coleta Polímero (feita em 2026-11-16) — o que foi registrado
Fonte: parquet oficial ANEEL (atualizado 2026-10-27, 1.173.901 linhas), SHA256 `a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24`. Original em `evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet` (um arquivo para todas as tarefas; o `evidencias/LEIA.txt` pede subpasta por tarefa, então isto é um desvio: confirmar com o coordenador).
- `buscas.csv`: 204 linhas (B0001–B0204), uma por tarefa mapeada. `evidencias.csv`: 168 linhas (`Dev3-Txxxx-E01`), só para tarefas cujo CNPJ consta no Polímero.
- `tarefas.csv`: as 204 tarefas ficaram **Em pesquisa** (executor, data_inicio, data_coleta, ids_relacionados, e evidência/período quando há). Nenhuma conclusão, decisão ou autoconferência foi registrada.
- `decisoes.csv` continua vazio de propósito. `manifesto_entrega.csv` está desatualizado e só se regenera no fim.
- Auxiliares: `polimero_resumo_por_cnpj.csv`, `polimero_extrato_ultimo_periodo.csv` (cadeia do último período), `scripts/extrai_polimero.py`, `scripts/registra_coleta_polimero.py`. Dado bruto baixado fica em `polimero/` (ignorado pelo git).
- Resultado: 63 CNPJs constam no Polímero (58 com último período 2026T3); **24 não constam**.

## ATENÇÃO DA CLÁUDIA (decisão humana — Claude não resolve sozinho)
```yaml
atencao_humana:
  1_cnpjs_ausentes_no_polimero: {n: 24, tarefas: 36, acao: "buscar em SIGET, atos ANEEL (CEDOC) e CVM pelo CNPJ exato; só então decidir Não comprovado ou grupo", cnpjs: [BRE 2 31188415000164, BRE 29774616000100, NBTE 09625321000156, ATE VI 08635011000150, BRE 4 41018598000123, BRE 3 31260687000128, EVOLTZ IV 07114999000149, DOM PEDRO II 36348379000172, Anastácio 54800488000160, ATE V 08232879000109, SLTE 13279118000142, CGI 27965298000120, PANTANAL 18726961000143, IEPSA 64523892000198, Rialma VII 63620382000176, Rialma T V 51715706000170, CT1 55082801000135, MANAUS TR 09584854000137, EVOLTZ VIII 10515756000127, CT2 56979361000186, BRLIG 27960581000160, BR2ET 66766672000110, Rialma T VI 52007076000142, ATE VII 08806925000136]}
  2_declaracao_antiga: {n: 5, acao: "ver se a última declaração está desatualizada; não presumir grupo", cnpjs: [ARTEON 28228019000109 2022T4 (T0469 T0640 T0677), Z2 28454067000115 2022T4 (T0374 T0634 T0683), Z3 28594202000128 2022T4 (T0549 T0609 T0684), ITAMARACA 29774606000166 2026T2 (T0499 T0605 T0686), SSP 42900251000172 2024T1 (T0386 T0588 T0695)]}
  3_varios_blocos_no_ultimo_periodo: {n: 4, acao: "decidir qual bloco vale; conferir no extrato", cnpjs: [LAZ 19698987000198 2 blocos (T0379 T0641 T0655), Firminópolis 24253735000195 2 blocos (T0416 T0657), PAMPA 32184487000104 3 blocos (T0563 T0618 T0692), EDF OITI 49008174000190 2 blocos (T0377 T0614 T0699)]}
  4_sem_cnpj_no_dado: {tarefas: [T0616 (lote 004/2014#1, ELETROSUL), T0622 (lote 005/2015#B3:07, EDP TRADING)], acao: "identificar CNPJ do vencedor manualmente"}
  5_cadeia_dos_63_cnpjs: "decidir grupo/papel/controle final de TODOS; o Polímero é só dado bruto. Atenção a nomes divergentes para o mesmo CNPJ (ex.: 43167616000164 aparece como NOVO HORIZON PARTICIPAÇÕES e HRZ TRANSMISSÃO E PARTICIPAÇÕES) e a controle compartilhado × minoritário."
  6_autoconferencia: "preencher você, em todas as tarefas que concluir (atestação humana)"
  7_desvio_de_evidencia: "CORRIGIDO em 2026-11-16: cada tarefa com Polímero tem recorte próprio em evidencias/Txxxx/ (179 pastas; novas linhas em evidencias.csv, 370 no total; linhas antigas mantidas, append-only). O parquet completo segue em evidencias/_compartilhado/ só como fonte, com SHA256."
  8_cartoes: "comentar no cartão e mover (In Progress/Done); CLAUDIA 1 tem horário de relato ambíguo (15:00 no título, 12:00 no corpo)"
```
### O que Claude PODE fazer
Baixar dados abertos oficiais; filtrar por CNPJ exato; registrar buscas e evidências mecânicas; marcar "Em pesquisa"; gerar rascunho da cadeia (como proposta); rodar validador; fazer backup, comparar com o commit anterior e commitar localmente.
### O que Claude NÃO pode fazer
Decidir grupo/controle; marcar "Concluída com evidência" ou "Não comprovado"; escrever `decisoes.csv`; preencher `autoconferencia`; atribuir grupo por nome parecido ou pela CVM; resolver CAPTCHA; alterar colunas imutáveis; regenerar o manifesto antes do fim; apagar/sobrescrever evidência; dar push sem pedido da Cláudia.
### O que o dev (Cláudia) NÃO deve fazer
Editar `buscas.csv`/`evidencias.csv`/`decisoes.csv` apagando linhas (só acrescentar; correção = nova linha); mexer no `dados/`; trocar IDs; marcar concluída sem evidência salva com SHA256; usar o Sheets para exportar o CSV final sem converter para `;` + UTF-8 BOM (pedir a Claude).

## Glossário do Polímero (regra da Cláudia + dicionário ANEEL v1.2, lido em 2026-11-16)
- **Controlador (regra da Cláudia):** quem tem a **maioria das ações** da empresa. **Não controlador:** tem ações, mas poucas.
- **Cuidado:** o rótulo "Controlador" do dataset da ANEEL **nem sempre é maioria**; há linhas "Controlador" com ≤50% (ex.: controle compartilhado 49,99% + 50,01% em Potengi Holdings). Rótulo ≠ regra: decisão humana.
- `PctParticipacaoNivelAcima`: participação em relação ao nível acima da árvore (o dicionário diz "em relação ao Agente/Primeiro Pai"; a leitura dos dados indica nível acima). **Não está multiplicado ao longo da cadeia** — não somar nem multiplicar sem checar.
- `IdcTrimestreFormulario`: 0 = declaração de mudança societária relevante; 1–4 = trimestres. Nível 0 = a empresa declarante; níveis 1+ = sócios acima.
- Sócios PF vêm com CPF mascarado (`***`) e sócios estrangeiros/pulverizados com CNPJ vazio (`nan`): não dá para confirmar identidade só pelo CNPJ.
- O mesmo CNPJ pode aparecer com nomes diferentes (ex.: 12906328000150 em PPTE; 10938103000150 em TPAE aparece como o próprio titular e como "V2I ENERGIA"): sinalizar, não corrigir.
- Rascunho do lote 1 (T0648–T0657): `rascunho_lote1_T0648-T0657.md` (proposta, sem decisão).

## Metodologia por seção: `documentacao/`
Leia `documentacao/README.md` e o arquivo da seção da tarefa (A, C, D, E, completude) antes de analisar; `documentacao/metodologia.yaml` é a versão de máquina. Se a pasta contradisser o `MANUAL.md`, o manual vence e a contradição entra aqui. Ao mudar a metodologia, atualizar o `.md` da seção, o `metodologia.yaml`, este arquivo e o `dev3.md`.
Papéis: **Jean é o sênior** (aprova método e critérios); Cláudia decide grupo/papel e atesta; Claude coleta, registra o mecânico e propõe.
A pasta `C:\taesa\taesa\.admin` (chat administrativo) fica **fora do repositório e não é necessária para a metodologia**; Claude não a lê sem pedido explícito da Cláudia. `.admin/` está no `.gitignore` por segurança.

## Doc para aprovação do Jean (lote 1, T0648–T0657)
https://claude.ai/artifact/78oTYxsddCCd1E9D11mLEZ — método, resultado por CNPJ, pontos de atenção e arquivos faltantes. **Não aplicar o método aos outros 77 CNPJs antes da aprovação do Jean.** Decisões pedidas a ele: (1) critério de controlador (maioria × rótulo ANEEL), (2) tratar os 24 CNPJs ausentes como "Não comprovado" após SIGET/CEDOC/CVM, (3) aceitar evidência compartilhada em `evidencias/_compartilhado/`, (4) como registrar anomalias do dado de origem.
O `rascunho_lote1_T0648-T0657.md` foi **refeito em 2026-11-16 montando a árvore pelo pai de cada linha** (a primeira versão usava só o nível e atribuía sócios ao pai errado, ex.: LXTE). Usar só a versão refeita.

## Arquivos que FALTAM para visualização e análise humana (ninguém pode considerar feito até existir)
| # | Falta | Para quê | Quem produz | Depende de |
|---|---|---|---|---|
| 1 | Planilha de decisão por CNPJ (Sheets) | registrar grupo, papel, controlador final, período, "Não comprovado"; aprovação do Jean | Claude gera o modelo; Cláudia preenche; Jean aprova | critério de controlador |
| 2 | Visão em árvore HTML por CNPJ | LXTE tem 62 linhas, cadeias EDP 21; Markdown não basta | Claude | aprovação do lote 1 |
| 3 | Resumo com topo da cadeia dos 63 CNPJs (controlador final, PF/PJ/estrangeiro/governo) | hoje só há o nível 1 | Claude | — |
| 4 | Lista de nomes divergentes por CNPJ | conferir identidade (V2I, State Grid) | Claude | — |
| 5 | Histórico por período dos CNPJs com declaração antiga (ARTEON, Z2, Z3, ITAMARACA, SSP) | só o último período foi extraído | Claude extrai; Cláudia analisa | — |
| 6 | Documentos de apoio dos 24 CNPJs ausentes (SIGET, atos CEDOC, CVM, pelo CNPJ exato) | base para "Não comprovado" ou grupo | **Cláudia** (portais podem ter CAPTCHA); Claude registra buscas | decisão do Jean |
| 7 | CNPJ de T0616 e T0622 | lotes de leilão sem CNPJ (ELETROSUL; EDP TRADING) | **Cláudia** | — |
| 8 | Exemplos de conclusão aprovada | padrão de redação; a pasta Dev2 não existe mais e o `MANUAL.html` da Dev3 não traz exemplos | **Jean/coordenador** fornece 1–2 | — |
| 9 | Dicionário do Polímero dentro do repositório | hoje só em `polimero/` (ignorado pelo git) | Claude copia para `evidencias/_compartilhado/` | — |
| 10 | Rotina de exportação do Sheets (`;`, UTF-8 BOM, tudo entre aspas, CRLF) | o Sheets exporta com vírgula e sem BOM | Claude (`scripts/`) | — |
| 11 | Validador automático (`scripts/`) | rodar as checagens antes de cada relato | Claude | — |
| 12 | Manifesto de entrega atualizado + zip da Dev3 | entrega final | Claude, só no fechamento | fim do trabalho |
| 13 | Lista de grupos econômicos cadastrados ("âncoras curadas") | o texto das tarefas fala em "grupo cadastrado", mas a lista não está no pacote; sem ela o "grupo proposto" é só o nome do controlador final | **Jean/coordenador** | — |

Regra de manutenção: toda vez que um destes itens for criado, riscar aqui e em `dev3.md`; toda vez que surgir um novo, acrescentar. Claude atualiza `CLAUDE.md` e `dev3.md` ao fim de cada etapa, antes de commitar.

## ESTADO ATUAL E O QUE FALTA (atualizado em 2026-11-16, 18h; plano combinado com a Cláudia)
**Plano em duas fases.** Fase 1: escanear todos os 87 CNPJs (coleta no Polímero, evidência com link direto, rascunho da cadeia e flags para revisão), sem decidir nada. Fase 2: com todos escaneados, voltar ao `MANUAL.md` passo a passo e a Cláudia decide **entre as evidências já registradas** (grupo, papel, controlador final ou Não comprovado). O que não tem resposta agora espera; Claude não preenche campo de decisão.
```yaml
fase_1_escaneamento:
  coleta_polimero: {feita: 87 CNPJs (204 tarefas), evidencias: 168, ausentes_no_polimero: 24}
  informativos_T0704_T0715: {status: Informativo, evidencias: 23 (E01 FRE + E02 Polímero), buscas: B0205-B0228, falta: autoconferencia}
  rascunho_e_flags_para_revisao:
    lote_1: {cnpjs: 10, tarefas: T0648-T0657, arquivo: rascunho_lote1_T0648-T0657.md}
    lote_2: {cnpjs: 20, tarefas: T0658-T0677, arquivos: [rascunho_lote2_T0658-T0677.md, revisao_lote2.csv], marcacao: "impedimento_proximo_passo = PARA REVISÃO HUMANA (57 tarefas)"}
    lote_3: {cnpjs: 20, tarefas: T0678-T0697, arquivos: [rascunho_lote3_T0678-T0697.md, revisao_lote3.csv], marcacao: "impedimento_proximo_passo = PARA REVISÃO HUMANA (55 tarefas)", gerado_em: 2026-11-16, todos_no_polimero: true, scripts: "gera_lote2.py e marca_revisao_lote2.py agora aceitam N INI FIM"}
    ainda_sem_rascunho: "37 CNPJs (6 do bloco D, T0698-T0703, mais os que só aparecem em A/C) e T0566, T0567, T0616, T0622; aguardando ok da Cláudia"
    restantes: "o resto até fechar os 87 CNPJs (cartão 3), mais T0566, T0567, T0616 e T0622"
fase_2_manual_e_decisao:
  por_tarefa_falta: [resultado_verificado, decisao_tomada, por_que_decidiu, valor_proposto, data_conclusao, ids_decisoes, autoconferencia, status final (Concluída com evidência ou Não comprovado)]
  decisoes_csv: "uma linha por decisão (ID próprio, valor anterior/proposto, fundamento, alternativas descartadas, IDs das evidências); hoje vazio"
  replicar: "decisão de um CNPJ vale para as tarefas dele em A, C e D (82 tarefas só nos 30 CNPJs de T0648-T0677)"
  depende_de_terceiros:
    jean: [critério de controlador (maioria × rótulo ANEEL), controle 50/50, aceitar evidência compartilhada, anomalias do dado, modelos de redação]
    coordenador: [lista de grupos cadastrados, exemplos de conclusão aprovada]
    cláudia_nos_portais: [24 CNPJs ausentes no Polímero (SIGET/CEDOC/CVM pelo CNPJ exato), CNPJ de T0616 e T0622]
  nao_preenchido_de_proposito_em_tarefas_csv: "resultado_verificado e demais campos de decisão das tarefas não informativas: são a conclusão e ficam para a Fase 2 (a Cláudia decide entre as evidências)"
fontes_rastreabilidade:
  regra: "link direto do documento bruto antes de qualquer tratamento; nunca link genérico de pasta/dataset"
  polimero: {url: "https://dadosabertos.aneel.gov.br/dataset/cb79864b-0cfd-475a-8b7a-f8f23d86cf31/resource/958af64f-863b-4557-a404-5729c4a06a09/download/composicao-societaria-polimero.parquet", sha256: a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24, arquivo: "evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet"}
  cvm_fre: {url: "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip", sha256_do_csv_extraido: b7c31703bd4e979124bd7bc9dd5bc0810fc5a1666eed8fcf7c661d1942ad992c, limite: "zip original não está no pacote; o hash é do CSV extraído em cvm/2026/"}
  limite: "os dois links apontam para o arquivo atual da fonte e mudam a cada atualização; a prova é link + data + SHA256 + cópia local"
```
O relato do cartão CLAUDIA 1 (coleta e flags feitas, nenhuma conclusão) foi redigido no formato de `COMO RELATAR (todos).md`; comentar no cartão e mover para Done é com a Cláudia.

## Regras
1. Identidade só por CNPJ/chave exata + período + unidade. Nome parecido não vale.
2. Sem prova → "Não comprovado" + buscas registradas + próximo documento. Nunca preencher ausência com zero ou grupo presumido.
3. CVM/FRE nunca atribui grupo. Alerta CVM × Polímero → "Informativo"; Polímero é a base.
4. Não resolver CAPTCHA nem contornar bloqueio; registrar URL, data e erro em `buscas.csv`.
5. Tarefa > 20 min: anotar `impedimento_proximo_passo` e seguir.
6. Nunca alterar colunas imutáveis. Nunca sobrescrever evidência. Decisão corrigida = nova linha com `substitui_decisao_id`.
7. Antes de gravar em qualquer CSV: backup, e depois comparar célula a célula com o original (só as colunas preenchíveis podem mudar).
8. A `autoconferencia` é atestação humana; nunca preencher por automação.

## Humano × automatizável
- **Humano:** decidir grupo/papel ou "Não comprovado"; CAPTCHA/login; autoconferência; comentar e mover o cartão; enviar o zip.
- **Automatizável (com aprovação por lote):** mapa tarefa→CNPJ, download do Polímero, SHA256, linhas de buscas/evidências, rascunho da cadeia, propagação entre tarefas do mesmo CNPJ, validador, texto do relato.

## Progresso
- [x] Backup `Dev3_ORIGINAL` (fora do repo, ao lado da pasta).
- [x] Informativos T0704–T0715 preenchidos em `tarefas.csv` (2026-11-16); `autoconferencia` pendente.
- [x] Mapa dos 87 CNPJs (`fila_por_cnpj.csv`); pendente identificar CNPJ de T0616 e T0622.
- [x] Coleta Polímero registrada (204 buscas, 168 evidências, 204 tarefas Em pesquisa); decisões pendentes (ver ATENÇÃO DA CLÁUDIA).
- [x] Informativos T0704–T0715: buscas B0205–B0228 e evidências (FRE `E01`, Polímero `E02`) registradas; `autoconferencia` pendente (script `scripts/registra_informativos.py`).
- [x] Lote 2 (CNPJs de T0658–T0677, 20 CNPJs): preparado para revisão, **sem decisão**: `rascunho_lote2_T0658-T0677.md` (árvores + flags), `revisao_lote2.csv` (lista de revisão: controlador direto, topo por maioria × por rótulo, flags, ação humana) e `impedimento_proximo_passo` das 57 tarefas desses CNPJs marcado "PARA REVISÃO HUMANA" (scripts `gera_lote2.py`, `marca_revisao_lote2.py`). Lote 2 gerado antes da aprovação do Jean ao lote 1, a pedido da Cláudia.
- [x] Estado atual e plano em duas fases registrados na seção "ESTADO ATUAL E O QUE FALTA" (2026-11-16).
- [ ] Lotes de ~10 CNPJs com decisão humana → T0566/T0567 → cadeia C → relato final → zip.
