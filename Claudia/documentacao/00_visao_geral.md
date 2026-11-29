# 00 — Visão geral e fluxo comum

## O que a análise responde
Para cada **concessão de transmissão** (contrato) o dado inicial diz que o **titular** não chega, pela cadeia de controle declarada à ANEEL (Polímero), a nenhum grupo econômico cadastrado. A análise documental verifica, em fonte oficial, **quem controla o titular** e registra a conclusão com prova, ou registra que **não foi possível comprovar**.

## Unidade de trabalho: o CNPJ titular
- As 208 tarefas de investigação se reduzem a **87 CNPJs únicos** (as seções D e C estão contidas na A).
- Resolver um CNPJ fecha as tarefas dele em A, C e D. Mapa: `../fila_por_cnpj.csv` (colunas `tarefas_A`, `tarefas_C`, `tarefas_D`, `contratos`).
- Exceções: T0616 e T0622 (lotes sem contrato, sem CNPJ), T0566 e T0567 (completude).

## Fluxo comum (todas as seções de investigação)
1. **Escolher** a tarefa (ou o CNPJ, que reúne as tarefas).
2. **Ler o recorte**: `dados/Txxxx.html` (leitura) e `dados/Txxxx.json` (completo). Anotar CNPJ, contrato, sigla e valores iniciais.
3. **Buscar a fonte oficial** (ver `06`): Polímero primeiro; SIGET, atos ANEEL (CEDOC) e CVM como apoio.
4. **Conferir chave, período e unidade**: CNPJ exato, ano/trimestre, natureza do valor. Nome parecido não vale.
5. **Salvar a evidência**: arquivo original, SHA256, localizador (linha/coluna/nó), período.
6. **Decidir**: concluída com evidência, ou "Não comprovado" (ver `08`). **A decisão é humana.**
7. **Registrar** em `buscas.csv`, `evidencias.csv`, `decisoes.csv` e `tarefas.csv` (ver `07`).
8. **Autoconferir** (campo `autoconferencia`, atestação humana) e propagar às tarefas do mesmo CNPJ.

## Estados de uma tarefa
`A iniciar` → `Em pesquisa` → `Concluída com evidência` | `Não comprovado`. Alertas informativos ficam `Informativo`. "Concluída com evidência" significa **pesquisa finalizada**, não alteração aplicada na base.

## O que nunca se faz
Inventar dado; preencher ausência com zero ou grupo presumido; atribuir grupo pela CVM; resolver CAPTCHA; alterar IDs ou colunas iniciais; sobrescrever evidência; apagar linha de `buscas`/`evidencias`/`decisoes`.

## Limites de tempo e bloqueios
Tarefa que passa de 20 minutos: anotar `impedimento_proximo_passo` e seguir. Portal fora do ar ou com CAPTCHA: registrar URL, data e erro em `buscas.csv` e seguir; não contornar.

## Quem faz o quê
Máquina: coleta, filtro, registro mecânico, rascunho, validação. Humano (Cláudia): decidir grupo/papel/controlador final, buscar em portais com CAPTCHA, autoconferência. Jean: aprova método e critério. Detalhe em `../CLAUDE.md`.
