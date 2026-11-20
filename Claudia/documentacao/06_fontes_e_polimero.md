# 06 — Fontes oficiais e como ler o Polímero

## Fontes permitidas (`../fontes_oficiais.csv`)
| Fonte | Endereço | Uso |
|---|---|---|
| Polímero (ANEEL) | dadosabertos.aneel.gov.br/dataset/composicao-societaria-polimero | **base**: cadeia societária |
| SIGET (ANEEL) | dadosabertos.aneel.gov.br/dataset/sistema-de-gestao-da-transmissao-siget | contrato, titular, CNPJ do agente |
| CVM FRE | dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/ | **só alerta complementar**; nunca atribui grupo |
| Atos ANEEL (CEDOC) | www2.aneel.gov.br/cedoc/ | atos de outorga, transferência de controle |
| Leilões ANEEL (bloco C) | leilao.aneel.gov.br (DadosLeilao, EditalDocumento) | resultado e edital do leilão |

Buscadores externos só ajudam a localizar; a evidência final aponta para o documento oficial. Não resolver CAPTCHA nem contornar bloqueio.

## O arquivo do Polímero usado
Parquet oficial atualizado em 2026-10-27 (1.173.901 linhas; 41 períodos, de 2018T1 a 2026T4; o 2026T4 tem só 366 linhas e nenhum dos 87 CNPJs aparece nele), SHA256 `a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24`, em `../evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet`. Dicionário v1.2 (PDF) em `../polimero/dm-composicao-societaria-polimero.pdf` (ignorado pelo git).

## Como a tabela está montada
Cada **declaração** é um **bloco** de linhas contíguas: começa numa linha de **nível 0** (o declarante, `NumCPFCNPJSocio` = CNPJ da empresa) e vai até o próximo nível 0. As linhas seguintes são os sócios, por nível (1 = sócio direto, 2 = sócio do sócio...).
| Coluna | Significado |
|---|---|
| `AnoExercicio`, `IdcTrimestreFormulario` | período; trimestre 0 = declaração de mudança societária relevante, 1–4 = trimestres |
| `NumNivelCadeiaSocietaria` | nível na árvore |
| `NumCPFCNPJPaiCadeiaSocietaria` / `NomRazSocPai…` | quem é o "pai" (a empresa possuída) |
| `NumCPFCNPJSocio` / `NomRazaoSocialSocio` | o sócio; PF vem como `***`; estrangeiro/pulverizado sem CNPJ |
| `PctParticipacaoNivelAcima` | participação **em relação ao nível acima**, não multiplicada pela cadeia |
| `DscTipoCadeiaSocietaria` | rótulo ANEEL: `Controlador`, `Não Controlador`, `Nulo` (raiz) |
| `IdcPerfilSocietario` | PJ, PF ou DC (demais controladores, ex.: pulverizadas) |

## Regra de leitura (importante)
1. **A árvore se monta pelo pai**, não pela posição das linhas. Os sócios de um nível não vêm agrupados sob o pai. A primeira versão do rascunho do lote 1 errou por isso (LXTE) e foi refeita.
2. Usar o **último período** de cada CNPJ, mas conferir também se ele está desatualizado (ex.: 2022T4).
3. Para período dentro do mesmo ano, lembrar que o trimestre 0 é "mudança relevante" e pode ser posterior aos trimestres 1–3.
4. Blocos duplicados idênticos no mesmo período não são conflito; blocos diferentes exigem análise.

## Controlador: a regra e o cuidado
- **Regra da Cláudia:** controlador é quem tem a **maioria das ações**; não controlador tem ações, mas poucas.
- **Cuidado:** o rótulo `Controlador` da ANEEL nem sempre é maioria (há linhas com 1,78%, 26,63%, 47,21%), e há 100% rotulado `Não Controlador` (ETTM). **Rótulo ≠ regra.** **[PENDENTE JEAN]** qual critério vale.
- Controle **compartilhado** (ex.: 50% e 50%) e controle **minoritário** exigem decisão humana, com justificativa.

## Identidade
Conferir CNPJ exato, período, unidade e natureza do valor. O mesmo CNPJ com nomes diferentes (V2I, State Grid) e CNPJ do titular aparecendo como sócio dele (TPAE) são **anomalias para registrar**, não para corrigir. PF com CPF mascarado e estrangeiro sem CNPJ: a identidade não fecha só pelo número.

## Como filtrar sem planilha
`../scripts/extrai_polimero.py` gera `../polimero_resumo_por_cnpj.csv` e `../polimero_extrato_ultimo_periodo.csv` para os 87 CNPJs. Na planilha, filtre `titular_cnpj` e, no extrato, leia a coluna `pai` junto com `NumNivelCadeiaSocietaria`.

## CVM (alerta)
Dados em `../cvm/2026/`. Servem para entender um alerta (bloco E), nunca para atribuir grupo.
