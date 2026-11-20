# 05 — Completude: T0566 e T0567

**Não são por CNPJ.** Cada tarefa examina uma coluna da tabela `dim_contrato_transmissao` (413 registros) com valores ausentes. Chave (`objeto_exato`): `dim_contrato_transmissao.<coluna>`.

| Tarefa | Coluna | Nulos | Preenchimento | Causa descrita |
|---|---|---|---|---|
| T0566 | `papel_controle` | 90 | 78,2% | "Titular sem grupo econômico identificado (fila de curadoria)" |
| T0567 | `titular_cnpj` | 1 | 99,8% | "Um contrato do SIGET está sem CNPJ do agente" |

## O que a tarefa pede
Examinar **apenas** os registros com a coluna ausente (o recorte do JSON lista os 90 e o 1). **Classificar por registro**: *dado encontrado*, *não aplicável*, *não publicado* ou *provável erro de extração*. Entregar valores e chaves, **sem executar SQL**.

## Passo a passo
1. Abrir `dados/T0566.json` (ou `T0567.json`); a lista está em `recortes_exatos`.
2. **T0566:** os 90 registros são, em essência, os mesmos titulares sem grupo das seções A, C e D. Resolver os CNPJs primeiro (`01`–`03`) e **reaproveitar**: para cada contrato, `papel_controle` só é preenchido se a cadeia foi comprovada (controlador, compartilhado, minoritário).
3. **T0567:** localizar o contrato do SIGET sem CNPJ (campo `siget_linha` do registro) e procurar o CNPJ do agente no SIGET ou nos atos ANEEL pelo nome/sigla e número do contrato, **confirmando por documento oficial**. Nome parecido não basta.
4. Classificar cada registro e registrar a justificativa e a fonte.

## O registro de T0567 (já lido no JSON)
Contrato `032/2018`, `siget_linha` 69, `data_assinatura` 1996-06-04, `data_termino` 2026-06-03, sem sigla, sem empreendimento e sem RAP. **Ponto de atenção:** as datas (1996 a 2026) não combinam com um contrato numerado como de 2018; conferir no SIGET e nos atos antes de qualquer conclusão (pode ser erro de extração).

## Cuidados
- "Sem prova" = classificar como *não publicado* ou deixar "Não comprovado" com buscas; **não** preencher com valor presumido.
- Fechar **depois** dos CNPJs: é a tarefa final do CLAUDIA 3 (junto com a conferência da cadeia do lote).

## Critério de entrega
Tabela por registro (contrato, classificação, valor encontrado ou motivo, fonte e localizador) + decisão e evidências nos CSVs.
