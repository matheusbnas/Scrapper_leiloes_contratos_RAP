# Resumo: informativos T0704–T0715 e rastreabilidade (16/11/2026)

## O que foi feito
- **Os 12 informativos estão com evidência registrada** (commit `93aa37d`, já no remoto). Cada um ganhou duas buscas e as evidências correspondentes. O texto de resultado e decisão, preenchido antes, não foi alterado.
- **Em `tarefas.csv`** foram preenchidos só `data_coleta`, `evidencia_url`, `evidencia_arquivo`, `evidencia_sha256`, `evidencia_localizador`, `periodo_referencia` e `ids_evidencias`. Status, decisão e `autoconferencia` ficaram como estavam, e o `decisoes.csv` continua vazio.
- **Checagens:** as linhas antigas dos CSVs não mudaram, os arquivos citados existem e os SHA256 conferem. O backup dos três CSVs foi feito antes de gravar.
- **Script reproduzível:** `scripts/registra_informativos.py` (aborta se já tiver rodado).

## O que cada informativo mostra
- **O alerta se confirma:** o FRE da CVM declara 50% ou 100% de participação no titular. As linhas conferem com o que a ficha indicava.
- **11 dos 12 titulares constam no Polímero**, com declaração em 2026T3. O alerta fala em "sem grupo", não em "fora do Polímero".
- **T0704 (SLTE, 13279118000142) não consta no Polímero.** A busca ficou registrada como "sem ocorrência".
- **Nenhum grupo foi atribuído e nenhuma decisão foi tomada.** Os informativos mantêm o Polímero como base, como manda o manual.

## Fontes (rastreabilidade)
Cada evidência aponta para o documento bruto, antes de qualquer tratamento.

| Fonte | Link direto do documento | Arquivo local | SHA256 |
|---|---|---|---|
| Polímero/ANEEL, atualizado em 2026-10-27 | https://dadosabertos.aneel.gov.br/dataset/cb79864b-0cfd-475a-8b7a-f8f23d86cf31/resource/958af64f-863b-4557-a404-5729c4a06a09/download/composicao-societaria-polimero.parquet | `evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet` | `a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24` |
| FRE da CVM, 2026 | https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip | `cvm/2026/fre_cia_aberta_participacao_sociedade_2026.csv` | `b7c31703bd4e979124bd7bc9dd5bc0810fc5a1666eed8fcf7c661d1942ad992c` |

- **Localizador:** o do Polímero é "linhas X–Y (índice 0-based; nível 0 = declaração)". O da CVM é "linha N (1-based, contando o cabeçalho)".
- **Links conferidos em 2026-11-16:** os dois respondem 200, e o do Polímero tem o tamanho e a data esperados.
- **Links genéricos evitados:** a página do dataset (`…/dataset/composicao-societaria-polimero`) e o diretório da CVM (`…/FRE/DADOS/`) aparecem só nos campos `links_oficiais` e `url_a`/`url_b` das fichas. Eles não foram usados como evidência.

## Ressalvas
1. **FRE:** o SHA256 da CVM é do CSV extraído que já estava em `cvm/2026/`. O zip oficial não está no pacote e não dá para provar que o CSV é idêntico ao conteúdo dele. Isso está dito nas limitações de cada evidência.
2. **Os links mudam:** os dois apontam para o arquivo atual da fonte, e o do Polímero muda a cada atualização trimestral. A prova é o conjunto link + data da coleta + SHA256 + cópia local.
3. **Desvio do manual:** o manual e o `LEIA.txt` pedem uma subpasta por tarefa (`evidencias/Txxxx/E001_…`). Foi mantido um único arquivo compartilhado do Polímero. O Jean ainda não aceitou esse desvio.
4. **Autoconferência:** continua vazia nos 12 informativos. Só a Cláudia pode preencher.
5. **Fora dos informativos:** as outras 204 tarefas seguem em "Em pesquisa", só com coleta mecânica. Nenhuma tem conclusão, decisão ou "Não comprovado".
6. **As fontes dos 24 CNPJs ausentes** (SIGET, CEDOC, CVM) ainda não foram coletadas. Quando forem, cada achado precisa do link do documento específico, com a data do acesso.
7. **Interpretação do pedido de rastreabilidade:** "link direto do documento bruto, antes de qualquer tratamento". Se a intenção era o link do ato específico, e não do arquivo do dataset, os registros precisam de ajuste.
