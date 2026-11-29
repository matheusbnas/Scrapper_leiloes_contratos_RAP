"""Marca em tarefas.csv (coluna impedimento_proximo_passo) as tarefas dos 20 CNPJs do lote 2 como 'Para revisão humana'.
Só altera linhas cujo valor atual é o texto padrão da coleta; não mexe em status, resultado, decisão, autoconferencia nem em outros CSVs."""
import csv, io

PADRAO = 'Aguardando análise humana da cadeia de controle e decisão (grupo/papel ou Não comprovado). Nenhuma conclusão registrada.'


def lerc(p):
    return list(csv.reader(io.StringIO(open(p, 'rb').read().decode('utf-8-sig'), newline=''), delimiter=';'))


tar = lerc('tarefas.csv')
H = tar[0]
ix = {c: i for i, c in enumerate(H)}
rev = list(csv.DictReader(open('revisao_lote2.csv', encoding='utf-8-sig', newline=''), delimiter=';'))
fila = {r['titular_cnpj']: r for r in csv.DictReader(open('fila_por_cnpj.csv', encoding='utf-8-sig', newline=''), delimiter=';')}
alvo = {}
for r in rev:
    f = fila[r['titular_cnpj']]
    for t in set(f['tarefas_A'].split() + f['tarefas_C'].split() + f['tarefas_D'].split()):
        alvo[t] = r
n = 0
for row in tar[1:]:
    r = alvo.get(row[0])
    if r is None:
        continue
    assert row[ix['impedimento_proximo_passo']] == PADRAO, (row[0], row[ix['impedimento_proximo_passo']])
    flags = r['flags_para_revisao'] or 'nenhuma flag automática'
    row[ix['impedimento_proximo_passo']] = (
        f"PARA REVISÃO HUMANA (lote 2): decidir grupo, papel e controlador final (ou Não comprovado) e preencher a autoconferência. "
        f"Ver {r['titular_cnpj']} em revisao_lote2.csv e rascunho_lote2_T0658-T0677.md. Flags: {flags[:300]}. Nenhuma conclusão registrada.")
    n += 1
o = io.StringIO()
csv.writer(o, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(tar)
open('tarefas.csv', 'wb').write(b'\xef\xbb\xbf' + o.getvalue().encode('utf-8'))
print('tarefas marcadas:', n)
