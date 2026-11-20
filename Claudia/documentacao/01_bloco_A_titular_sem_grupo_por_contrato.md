# 01 — Bloco A: Titular sem grupo econômico (por contrato)

**Tarefas:** T0367–T0564 (89). **Chave (`objeto_exato`):** número do contrato, ex. `016/2018`. **Prioridade:** P2. **Fontes do alerta:** `fonte_a` = SIGET_CONTRATO_AGENTE (`valor_a` = "SIGLA (CNPJ)", ex. `BRE 2 (31188415000164)`), `fonte_b` = ANEEL_POLIMERO (`valor_b` = nome do controlador declarado, ou vazio).

## O que a tarefa pede
Verificar, na fonte oficial, a cadeia de controle do **titular do contrato** e propor o grupo econômico **só se comprovado**.

## Duas situações no texto da tarefa (`por_que_verificar`)
| Situação | Tarefas | Significado |
|---|---|---|
| "sem declaração de composição societária no Polímero" | 31 | o titular não tinha declaração na foto inicial |
| "sem grupo econômico identificado pelas âncoras curadas" | 58 | há declaração, mas a cadeia não chega a um grupo cadastrado; `valor_b` traz o controlador declarado |

Observação: nossa verificação no dataset de 2026-10-27 achou 24 CNPJs ausentes (36 tarefas). As contagens diferem das da foto inicial; **vale o dataset oficial consultado**, e a diferença deve ser registrada, não corrigida.

## Passo a passo
1. Abrir `dados/Txxxx.html`; anotar contrato(s), `titular_cnpj`, sigla, `rap_siget_mm` e `declaracao_polimero` (período da última declaração).
2. Descobrir o CNPJ titular e ir para o **CNPJ** (ver `00`): consultar `../fila_por_cnpj.csv` e abrir as tarefas irmãs (A, C, D).
3. Polímero: filtrar pelo CNPJ, ver o último período e a cadeia (ver `06`). Se o CNPJ **não consta** em nenhuma posição, registrar a busca e buscar apoio em SIGET, atos ANEEL (CEDOC) e CVM pelo CNPJ exato.
4. Seguir sócios e percentuais até o controlador final; distinguir **controle compartilhado** e **minoritário** (regra em `06`).
5. Registrar o grupo proposto e o período **apenas se comprovados**. Ausência de cadeia não prova independência.
6. Salvar documentos, registrar evidências e decisão (ver `07`, `08`).

## Casos especiais já vistos
- **Vários contratos para o mesmo CNPJ:** NARANDIBA tem 3 tarefas no bloco A (T0420, T0449, T0523), contratos 004/2009, 009/2012 e 023/2012. A conclusão é a mesma para as três, mas cada tarefa recebe a sua linha de evidência.
- **Declaração antiga:** ARTEON, Z2 e Z3 (2022T4), ITAMARACA (2026T2), SSP (2024T1): conferir se está desatualizada, sem presumir grupo.
- **Blocos duplicados idênticos** no último período (LAZ, Firminópolis, EDF OITI): não é conflito; PAMPA tem 3 blocos diferentes e exige análise.

## Critério de entrega
Conclusão com chave, período, fonte oficial, arquivo/hash/localizador e justificativa; **ou** "Não comprovado" com buscas e impedimento.
