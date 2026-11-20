# 03 — Bloco D: Titular sem grupo, por CNPJ

**Tarefas:** T0648–T0703 (56). **Chave (`objeto_exato`):** `SIGLA — CNPJ 04705039000165`. **Prioridade:** P2. É a fila **por CNPJ** (os blocos A e C são por contrato e por lote); os 56 CNPJs estão contidos nos 87 do bloco A.

## O que a tarefa pede
Mesma pergunta do bloco A, já com o CNPJ pronto: "Titular de N contrato(s) sem grupo identificado. Controladores finais declarados: X." (`por_que_verificar`). Em 3 tarefas o texto diz "Controladores finais declarados: None" (sem declaração).

## Passo a passo (igual ao `como_resolver_passo_a_passo` da tarefa)
1. Abrir `dados/Txxxx.html`; identificar o CNPJ e os contratos.
2. No Polímero, filtrar pelo CNPJ, ano e trimestre (ver `06`). Usar o **último período**.
3. Seguir sócios, percentuais e caminho até o controlador final; distinguir controle compartilhado e minoritário.
4. Registrar grupo proposto e período apenas se comprovados. Ausência da cadeia não prova independência.
5. CVM só como alerta complementar.
6. Salvar documentos e registrar evidências/decisão. Não esperar vínculo de leilão de outro dev.

## Ordem de trabalho (cartões)
- CLAUDIA 1: T0648–T0677 (30 CNPJs). CLAUDIA 2: T0678–T0703 (26 CNPJs, mais 4 do bloco A).
- **Lote 1** (T0648–T0657): HORIZON ES, PPTE, LXTE, NARANDIBA, TPAE, ETTM, POTIGUAR, LAZ, LEST, Firminópolis. Rascunho em `../rascunho_lote1_T0648-T0657.md`; método em aprovação do Jean.

## Propagação
Cada CNPJ resolvido fecha também as tarefas dele nos blocos A e C. Fluxo: concluir uma vez, registrar **uma linha de evidência por tarefa** (mesmo arquivo compartilhado), e preencher `ids_relacionados`.

## Exemplo de leitura (HORIZON ES, T0648)
Polímero 2026T3: HORIZON TRANSMISSÃO ES (nível 0) → NOVO HORIZON PARTICIPAÇÕES S.A. (43167616000164), 100%, Controlador; a cadeia termina aí. O texto da tarefa já traz o mesmo controlador declarado. **Isto é dado bruto; a conclusão de grupo é da Cláudia.**

## Critério de entrega
Conclusão com chave, período, fonte oficial, arquivo/hash/localizador e justificativa, ou "Não comprovado" com buscas e impedimento.
