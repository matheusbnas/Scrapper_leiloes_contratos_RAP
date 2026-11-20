# 08 — Quando concluir, "Não comprovado" e como redigir

> Esta seção reúne o que o manual diz e **modelos propostos**. Os modelos de redação são **[PENDENTE JEAN]**: a pasta Dev2 (que poderia ter exemplos) não existe mais e o pacote não traz conclusão aprovada para copiar.

## Matriz de decisão
| Situação encontrada | Estado | O que registrar |
|---|---|---|
| Cadeia declarada até um controlador final, com fonte oficial e período, e identidade conferida | **Concluída com evidência** | grupo/papel proposto, período, evidências, justificativa |
| CNPJ não consta no Polímero e as outras fontes oficiais também não trazem a cadeia | **Não comprovado** | buscas (URL, data, erro), próximo documento necessário |
| Cadeia incompleta, controle compartilhado indefinido, nomes divergentes, vários blocos diferentes | **Em pesquisa** até a Cláudia decidir, ou **Não comprovado** com o impedimento | o ponto em aberto e a próxima fonte |
| Alerta CVM × Polímero (bloco E) | **Informativo** | Polímero como base; sem grupo |

"Sem prova suficiente" nunca vira zero, "sem grupo" nem grupo presumido. Ausência de cadeia **não prova independência**.

## Checagens antes de concluir (todas)
Objeto correto · fonte oficial salva · período e unidade · localizador exato · fundamento · IDs das evidências · limites da conclusão · autoconferência da Cláudia.

## Modelos de redação (propostos)
**Concluída com evidência**
- resultado_verificado: "Pelo Polímero (ANEEL, 2026T3, linhas {a}–{b}), {titular} ({cnpj}) é controlado por {controlador} ({cnpj_ctrl}) com {pct}%."
- decisao_tomada: "Grupo proposto: {grupo}; papel: {papel}. Aplicação na base fica com o coordenador."
- por_que_decidiu: "Controlador com maioria das ações ({pct}%) na cadeia declarada; identidade conferida por CNPJ; período {periodo}."
- limitacoes: "O percentual é sobre o nível acima; não foi calculado o percentual indireto."

**Não comprovado**
- resultado_verificado: "Não comprovado: o CNPJ {cnpj} não consta no Polímero (arquivo de 2026-10-27) em nenhuma posição."
- decisao_tomada: "Mantido sem grupo; nenhuma atribuição."
- impedimento_proximo_passo: "Consultar SIGET, atos ANEEL (CEDOC) e CVM pelo CNPJ exato; {fonte} pediu CAPTCHA em {data}."

## Pontos em aberto para o Jean (afetam a conclusão)
1. **Critério de controlador:** maioria das ações × rótulo ANEEL.
2. **"Grupo econômico cadastrado":** o texto das tarefas fala em "âncoras curadas". A **lista de grupos cadastrados não está no pacote**. Sem ela, o "grupo proposto" é o **nome do controlador final**, e o casamento com o cadastro fica com o coordenador.
3. **Controle compartilhado 50/50** (ex.: NARANDIBA): vale como controlador?
4. **Evidência compartilhada** em `evidencias/_compartilhado/`.
5. **Anomalias do dado** (V2I, State Grid, NC Energia, CNPJ do próprio titular): como registrar sem corrigir a origem.
6. **Modelos de redação** acima.

## Propagação
Concluir uma vez por CNPJ; registrar **uma linha de evidência por tarefa** (blocos A, C e D); manter `ids_relacionados`. T0566 reaproveita as conclusões dos CNPJs (ver `05`).
