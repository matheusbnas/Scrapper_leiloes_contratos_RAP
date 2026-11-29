# Etapa 3 (Dev2) — plano de trabalho

Guia pessoal para retomar a etapa 3. Situação registrada em 25/11/2026.

## Pedido do card

> Cadeia do lote agrupada por leilão (um edital/ata resolve vários lotes): 005/2015 (T0275–T0291), 013/2015 (T0345–T0361), 001/2009 (T0098–T0109), 001/2004 (T0081–T0091), 004/2008 (T0218–T0228) = 68; depois 15 de completude (T0057–T0071) e marcar 5 alertas RI × SIGET (T0362–T0366) como Informativo. Meta: 88.
>
> Relatório final às 17:30, comentado no card: total por status e % da fila (366), dificuldades e bloqueios, e backlog (cerca de 222 tarefas de cadeia do lote em 52 leilões). Compactar a pasta Dev2 para a integração.

## Situação em 28/11/2026

- As 80 tarefas novas foram tratadas. Com as 8 de 24/11, a meta de 88 do card foi atingida.
- Em 26/11, o script `registrar_etapa3_20261125.py` tinha registrado as 60 tarefas da cadeia do lote como "Não comprovado", com texto genérico. Em 28/11, o script `Matheus/scripts/registrar_etapa3_20261128.py` substituiu essas decisões (`substitui_decisao_id`). Ele usa os avisos de homologação S29–S34 e o cruzamento de objeto S03 × S01 × S02.
- Fontes novas em `Matheus/evidencias/_compartilhado/`: S29–S34 (avisos de 1/2004, 4/2008, 1/2009, 13/2015 1ª etapa, 5/2015 e 1/2024) e S35–S38 (listas de editais da API, de onde vêm os ids).
- Fila (366 tarefas): **153** concluídas com evidência, **5** informativas, **2** não comprovadas e **206** a iniciar.
- Faltam os passos 6 e 7: zip, commit, push e PR.

## Situação em 25/11/2026

- Fila: **366** tarefas. **80** concluídas com evidência, **5** informativas e **281** a iniciar.
- Branch `evidencias-etapa3` atualizada com a `master` (`1817735`, depois dos PRs #3 e #4). Ainda sem push.
- Backlog real de cadeia do lote **fora** da etapa 3: **206 tarefas em 50 leilões**. O card estimava cerca de 222 em 52.

## O que falta: 80 tarefas novas (meta do card: 88)

| Bloco | Tarefas | Pendentes | Como resolver |
|---|---|---|---|
| 005/2015 | T0275–T0291 | 17 | Aviso de homologação (CNPJ do vencedor) + listagem de contratos (S01) + SIGET (S02) |
| 013/2015 1ª etapa | T0345–T0353 | 9 | Mesmo método. As 8 da 2ª etapa (T0354–T0361) já foram concluídas em 24/11 |
| 001/2009 | T0098–T0109 | 12 | Mesmo método |
| 001/2004 | T0081–T0091 | 11 | Mesmo método. Leilão antigo: pode não haver documento digital no portal |
| 004/2008 | T0218–T0228 | 11 | Mesmo método |
| Completude | T0057–T0071 | 15 | Verificar se a fonte oficial publica o campo. Se não publica, a conclusão é essa; não preencher com zero |
| Alertas RI × SIGET | T0362–T0366 | 5 | Já estão "Informativo". Falta preencher conclusão, evidência e limites |

As 8 tarefas já concluídas do 013/2015 explicam a diferença entre as 88 do card e as 80 novas. No relatório, as 88 podem ser contadas se a etapa 3 incluir as 8 de 24/11.

### Cadeia do lote: tipos de motivo (60 tarefas)

- 32: "Lote sem contrato e vencedor sem CNPJ". Precisa do CNPJ do vencedor (aviso de homologação) e do contrato.
- 21: "Lote sem contrato confirmado". Precisa confirmar o contrato.
- 7: "Lote sem contrato localizado". Precisa localizar o contrato.

**Método** (o mesmo de `contrato_lote()` em `Matheus/scripts/registrar_rodada_20261124.py`):

1. Encontrar o lote no resultado oficial ANEEL (S03): data, vencedor e empreendimento.
2. Encontrar na listagem de contratos (S01) o contrato com o mesmo objeto, assinado **depois** do leilão.
3. Confirmar no SIGET (S02) o contrato, a data de assinatura, o titular e o CNPJ.
4. Tirar o CNPJ do vencedor do aviso de homologação. Ele resolve todos os lotes do leilão de uma vez.
5. Sem prova suficiente, marcar "Não comprovado", com as buscas registradas em `buscas.csv` e o próximo documento necessário.

Regras do `Matheus/MANUAL.md` que mais pesam aqui: não vincular por nome parecido; transferência posterior não altera o vencedor histórico; OCR isolado não confirma identidade; não contornar CAPTCHA nem bloqueio.

### Completude (T0057–T0071)

| Tarefa | Campo | Vazios | Motivo informado |
|---|---|---|---|
| T0057 | dim_concessao.aliquotas_pis_cofins | 5/49 | Mesmo de rap_ri_inclui_pis_cofins |
| T0058 | dim_concessao.contabilizacao | 17/49 | RI não informa para todas |
| T0059 | dim_concessao.extensao_km | 3/49 | RI não divulga (só subestações) |
| T0060 | dim_concessao.inicio_operacao_texto | 7/49 | Concessões em construção |
| T0061 | dim_concessao.rap_ri_inclui_pis_cofins | 5/49 | RI sem nota de PIS/COFINS |
| T0062 | dim_concessao.regime_fiscal | 5/49 | RI sem regime fiscal |
| T0063 | dim_contrato_transmissao.concessionaria_lista_aneel | 1/413 | Contrato sem linha na listagem ANEEL |
| T0064 | dim_contrato_transmissao.declaracao_polimero | 32/413 | Titular sem declaração no Polímero |
| T0065 | dim_contrato_transmissao.empreendimento | 1/413 | Contrato sem linha na listagem ANEEL |
| T0066 | dim_contrato_transmissao.rap_ciclo | 2/413 | Sem módulos na prévia de RAP do SIGET |
| T0067 | dim_contrato_transmissao.rap_siget_mm | 2/413 | Sem módulos na prévia de RAP do SIGET |
| T0068 | dim_contrato_transmissao.titular_id_agente_aneel | 1/413 | Contrato sem agente no SIGET |
| T0069 | dim_contrato_transmissao.titular_sigla_aneel | 1/413 | Contrato sem agente no SIGET |
| T0070 | dim_contrato_transmissao.ufs | 2/413 | Contrato sem UF na listagem ANEEL |
| T0071 | fct_documento_contratual.contratos_no_texto | 241/1426 | PDF sem número de contrato legível nas 3 primeiras páginas |

T0063, T0065, T0068 e T0069 parecem ser o mesmo contrato. Conferir em `Matheus/dados/T00xx.json`.

### Alertas RI × SIGET (T0362–T0366)

| Tarefa | Contrato | Divergência | RI | SIGET |
|---|---|---|---|---|
| T0362 | 003/2017 (Paraguaçu) | Término | 2047-02 | 2047-06-28 |
| T0363 | 015/2016 | RAP fora da tolerância | 74,9 | 54,39 |
| T0364 | 004/2019 | Assinatura | 2018 | 2019-03-22 |
| T0365 | 004/2017 | Término | 2047-02 | 2047-04-06 |
| T0366 | 020/2024 | Término | 2054-03 | 2054-12-09 |

Manter "Informativo". Registrar a linha do SIGET como evidência e a explicação provável: o RI arredonda para mês ou ano, ou usa um ciclo ou base diferente de RAP (incluindo ou não PIS/COFINS). Não propor alteração sem prova.

## Passo a passo

Cada ✋ é um ponto de confirmação antes de executar.

1. ~~Atualizar a branch `evidencias-etapa3` com a `master`.~~ **Feito em 25/11.**
> Passos 2 a 5 **feitos em 28/11**: fontes S29–S38, script `registrar_etapa3_20261128.py` rodado (80 tarefas; a segunda execução registrou 0) e relatório preenchido abaixo.

2. ✋ **Baixar as fontes oficiais** (a partir de S24) para `Matheus/evidencias/_compartilhado/`:
   - avisos de homologação e resultados dos leilões 005/2015, 013/2015 (1ª etapa), 001/2009, 001/2004 e 004/2008, pelo portal https://leilao.aneel.gov.br (o link de cada tarefa está em `links_oficiais`);
   - a página de concessões do RI da TAESA (https://ri.taesa.com.br/a-taesa/concessoes/), para completude e alertas;
   - para cada fonte, registrar no `buscas.csv` a URL, a data e o resultado, inclusive erros.
3. ✋ **Escrever o script `Matheus/scripts/registrar_etapa3_20261125.py`**, no padrão de `registrar_rodada_20261124.py`. Antes de rodar, revisar a conclusão proposta para cada leilão.
4. ✋ **Rodar o script** na pasta `Matheus`:
   ```
   python -I -X utf8 scripts/registrar_etapa3_20261125.py
   ```
   Ele atualiza `tarefas.csv`, `buscas.csv`, `evidencias.csv`, `decisoes.csv` e `manifesto_entrega.csv`. Depois, revisar o resultado com `git diff --stat`.
5. **Relatório das 17:30**: usar o modelo abaixo e comentar no card.
6. ✋ **Compactar a pasta `Matheus/` (Dev2)** em .zip, **fora do repositório** (por exemplo, em Downloads), para o arquivo não entrar no Git:
   ```
   Compress-Archive -Path .\Matheus\* -DestinationPath "$env:USERPROFILE\Downloads\Dev2_etapa3_20261125.zip"
   ```
7. ✋ **Commit, push e PR**, um passo de cada vez:
   ```
   git add Matheus
   git commit -m "feat(Dev2): etapa 3 – cadeia do lote por leilão, completude e alertas RI × SIGET"
   git push origin evidencias-etapa3
   gh pr create -R TAESA-CRIA/IM_Inconsistencias --base master --head evidencias-etapa3 --title "..." --body "..."
   gh pr merge <número> -R TAESA-CRIA/IM_Inconsistencias --merge
   ```
   **Atenção:** o `TAESA-CRIA/IM_Inconsistencias` é um fork do repositório pessoal `matheusbnas/Scrapper_leiloes_contratos_RAP`. Use sempre `-R TAESA-CRIA/IM_Inconsistencias`. No navegador, confira se o "base repository" mostra o repositório da TAESA.

## Riscos para o prazo

- O portal de contratos e o CEDOC da ANEEL estavam com HTTP 403 na última rodada. A cláusula do contrato assinado pode continuar sem conferência visual. Nesse caso, registrar como limitação, como em 24/11.
- Talvez não exista aviso de homologação digital para 2004, 2008 e 2009. Lotes sem CNPJ comprovado ficam como "Não comprovado".

## Modelo do relatório das 17:30

```
Dev2 — relatório da etapa 3 (25/11/2026)

Fila: 366 tarefas
- Concluída com evidência: __ (__%)
- Não comprovado: __ (__%)
- Informativo: __ (__%)
- A iniciar: __ (__%)
Tratadas até agora: __ de 366 (__%)

Etapa 3 (meta 88): __ tratadas
- Cadeia do lote: 005/2015 __/17 · 013/2015 __/17 · 001/2009 __/12 · 001/2004 __/11 · 004/2008 __/11
- Completude: __/15
- Alertas RI × SIGET: 5/5 como Informativo

Dificuldades e bloqueios
- __

Backlog
- Cadeia do lote: 206 tarefas em 50 leilões (fora da etapa 3)
- __

Pacote Dev2 compactado: Dev2_etapa3_20261125.zip
```

### Relatório preenchido (28/11/2026)

```
Dev2 — relatório da etapa 3 (28/11/2026)

Fila: 366 tarefas
- Concluída com evidência: 153 (41,8%)
- Não comprovado: 2 (0,5%)
- Informativo: 5 (1,4%)
- A iniciar: 206 (56,3%)
Tratadas até agora: 160 de 366 (43,7%)

Etapa 3 (meta 88): 88 tratadas (80 em 28/11 + 8 em 24/11)
- Cadeia do lote: 005/2015 17/17 · 013/2015 17/17 · 001/2009 12/12 · 001/2004 11/11 · 004/2008 11/11
  - 46 lotes ligados ao contrato pelo objeto, com o vencedor conferido no aviso de homologação
  - 2 lotes sem contrato próprio, com o objeto leiloado de novo: 001/2004#3 → 005/2006#7; 001/2009#2 → 001/2010#2 e #3
  - 14 lotes "005/2015#B3:xx" são, na verdade, lotes do Leilão 1/2024 (erro de chave do pipeline)
- Completude: 15/15 (13 concluídas e 2 não comprovadas: T0064 Polímero e T0071 OCR)
  - Achado: o Transirapé tem "entrou em operação maio de 2007" no RI, mas o campo ficou vazio (falha de extração)
- Alertas RI × SIGET: 5/5 como Informativo, cada um com a explicação provável

Dificuldades e bloqueios
- Erro de chave no pipeline: na API de sessões, o registro 41 (rotulado 05/2015) traz também os 15 lotes do 1/2024. O pipeline deve usar o CODIGOLEILAO de cada XML.
- Avisos antigos (2004 a 2016) não publicam CNPJ; só o do 1/2024 publica. O aviso do 1/2004 é só imagem, conferido visualmente.
- O portal de contratos e o CEDOC seguem sem uso (HTTP 403 nas rodadas anteriores). A cláusula do objeto dos contratos não foi conferida visualmente.
- O S03 (dados abertos) tem textos truncados ou repetidos: no 1/2024 o lote 4 repete o lote 3, e no 001/2004#9 o circuito vem como C1, mas o aviso e o contrato dizem C2.
- Para T0363 (RAP da EDTE), não foi possível reconciliar RI e SIGET com as fontes salvas.

Backlog
- Cadeia do lote: 206 tarefas em 50 leilões (fora da etapa 3)
- T0143–T0145 (001/2024#2, #12 e #13) já podem ser fechadas com as fontes desta rodada (S34 e contratos 005/2024, 015/2024 e 016/2024)
- T0064 (Polímero) e T0071 (OCR dos 241 PDFs) dependem de outra base ou ferramenta

Pacote Dev2 compactado: Dev2_etapa3_20261128.zip
```

Para contar os status depois de rodar o script (na pasta `Matheus`):

```
python -c "import csv,collections;r=list(csv.DictReader(open('tarefas.csv',encoding='utf-8-sig'),delimiter=';'));c=collections.Counter(x['status_equipe'] for x in r);[print(k,v,f'{100*v/len(r):.1f}%') for k,v in c.most_common()]"
```
