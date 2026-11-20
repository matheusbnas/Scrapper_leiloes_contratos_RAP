# 04 — Bloco E: Alertas informativos CVM × Polímero

**Tarefas:** T0704–T0715 (12). **Chave (`objeto_exato`):** CNPJ do titular. **Tipo:** "Somente informativo". **Prioridade:** P3. **Estado final:** `Informativo`. **Status:** já preenchidas em `tarefas.csv` em 2026-11-16.

## O que é
O alerta diz: o FRE (CVM) declara participação de **50% ou mais** em um titular que o Polímero (ANEEL) deixa **sem grupo identificado**. Isso **não prova** controle exclusivo nem conflito, porque os períodos das duas fontes podem divergir.
- `fonte_a` = CVM_FRE (`valor_a` = declarante, CNPJ e %), `fonte_b` = ANEEL_POLIMERO (`valor_b` = titular).

## Regra
O **Polímero permanece a fonte base**. O FRE **não autoriza atribuir grupo**. Alertas informativos não precisam ser corrigidos.

## Passo a passo
1. Ler no recorte os valores e períodos do CNPJ.
2. Conferir no JSON: `objeto`, `valor_a`, `valor_b`, o `titular_cnpj` no recorte e o percentual ≥ 50.
3. Preservar a fonte base; não criar grupo pela CVM.
4. Registrar só a conclusão informativa e seus limites. Não propor alteração sem prova.

## O que preencher em `tarefas.csv`
`executor_nome`, `data_inicio`, `data_conclusao`, `resultado_verificado`, `decisao_tomada`, `por_que_decidiu`. Opcional: uma linha em `decisoes.csv` (`Dev3-T0704-D01`). Não exige `buscas.csv` nem `evidencias.csv`. `autoconferencia`: da Cláudia.

## Modelo de texto usado (conferido contra os JSONs)
- resultado: "Alerta confirmado como informativo. O FRE declara {pct}% de {declarante} em {titular} (CNPJ {cnpj}); o Polímero não identifica grupo para o titular."
- decisão: "Mantido como Informativo. Polímero permanece como fonte base. Nenhum grupo atribuído."
- motivo: "O FRE não autoriza atribuir grupo. O alerta não prova controle nem conflito, pois os períodos podem divergir."

## Onde estão os dados da CVM
Local: `../cvm/2026/` (extração do `fre_cia_aberta_2026.zip`; versionada em commit próprio). Para o alerta, o arquivo é `fre_cia_aberta_participacao_sociedade_2026.csv`. Os dados vêm de `dados.cvm.gov.br`, uma lista de .zip, não de um documento único.

## Observação
NARANDIBA (CNPJ 10337920000153) é o informativo T0705 **e** tem 4 tarefas de investigação (T0420, T0449, T0523, T0651). O informativo não substitui a investigação.
