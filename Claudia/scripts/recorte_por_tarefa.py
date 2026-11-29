"""Corrige o desvio do evidencias/LEIA.txt: um recorte do Polímero por tarefa em evidencias/Txxxx/.
Append-only em evidencias.csv; em tarefas.csv só colunas preenchíveis (ids_evidencias, e evidencia_* nas não informativas)."""
import csv, io, os, re, sys, hashlib, shutil
import pandas as pd
RAIZ = sys.argv[1]
os.chdir(RAIZ)
PAR = 'evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet'
SHA_PAR = 'a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24'

def lerc_bytes(p):
    return open(p, 'rb').read()
def parse(b):
    return list(csv.reader(io.StringIO(b.decode('utf-8-sig'), newline=''), delimiter=';'))
def serializa(rows):
    o = io.StringIO(); csv.writer(o, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(rows)
    return b'\xef\xbb\xbf' + o.getvalue().encode('utf-8')

bev, btar = lerc_bytes('evidencias.csv'), lerc_bytes('tarefas.csv')
ev, tar = parse(bev), parse(btar)
assert serializa(ev) == bev and serializa(tar) == btar, 'regravar sem alterar não é idêntico: abortar'
assert hashlib.sha256(open(PAR, 'rb').read()).hexdigest() == SHA_PAR

df = pd.read_parquet(PAR).reset_index(drop=True)
H = ev[0]; ie = {c: i for i, c in enumerate(H)}
HT = tar[0]; it = {c: i for i, c in enumerate(HT)}
TAR = {r[0]: r for r in tar[1:]}
INFORMATIVA = {t for t, r in TAR.items() if r[it['status_equipe']] == 'Informativo'}

def proximo_id(t):
    n = max(int(r[ie['evidencia_id']].rsplit('-E', 1)[1]) for r in ev[1:] if r[ie['numero_tarefa']] == t)
    return n + 1

novas = []
for r in ev[1:]:
    if r[ie['arquivo_relativo']] != PAR:
        continue
    t = r[ie['numero_tarefa']]
    blocos = [(int(a), int(b)) for a, b in re.findall(r'linhas (\d+)-(\d+)', r[ie['pagina_linha_coluna_no']])]
    assert blocos, (t, r[ie['pagina_linha_coluna_no']])
    n = proximo_id(t) + sum(1 for x in novas if x[ie['numero_tarefa']] == t)
    eid = f'Dev3-{t}-E{n:02d}'
    per = r[ie['periodo_referencia']]
    rel = f'evidencias/{t}/E{n:02d}_polimero_recorte_{per}.csv'
    os.makedirs(f'evidencias/{t}', exist_ok=True)
    partes = []
    for a, b in blocos:
        p = df.iloc[a:b + 1].copy(); p.insert(0, 'indice_original_no_parquet', range(a, b + 1)); partes.append(p)
    out = pd.concat(partes)
    assert not os.path.exists(rel), rel
    out.astype(str).to_csv(rel, sep=';', index=False, encoding='utf-8-sig', quoting=csv.QUOTE_ALL, lineterminator='\r\n')
    sha = hashlib.sha256(open(rel, 'rb').read()).hexdigest()
    loc = ('todas as linhas do arquivo (cabeçalho na linha 1); índices originais no parquet: '
           + '; '.join(f'{a}-{b}' for a, b in blocos) + ' (coluna indice_original_no_parquet)')
    nova = list(r)
    nova[ie['evidencia_id']] = eid; nova[ie['arquivo_relativo']] = rel; nova[ie['sha256']] = sha
    nova[ie['pagina_linha_coluna_no']] = loc
    nova[ie['limitacoes']] = (f'Recorte do parquet oficial ANEEL (atualizado 2026-10-27, SHA256 {SHA_PAR}, cópia em {PAR}), '
                              f'extraído do mesmo localizador de {r[ie["evidencia_id"]]}; corrige o desvio do LEIA.txt (subpasta por tarefa). '
                              + r[ie['limitacoes']])
    novas.append(nova)
    tr = TAR[t]
    tr[it['ids_evidencias']] = (tr[it['ids_evidencias']] + ' ' + eid).strip()
    if t not in INFORMATIVA:
        tr[it['evidencia_arquivo']] = rel; tr[it['evidencia_sha256']] = sha; tr[it['evidencia_localizador']] = loc

for d in ('evidencias.csv', 'tarefas.csv'):
    shutil.copy2(d, os.path.join(sys.argv[2], d + '.bak_antes_recorte'))
open('evidencias.csv', 'wb').write(serializa(ev + novas))
open('tarefas.csv', 'wb').write(serializa(tar))
print('recortes criados:', len(novas), '| tarefas informativas tocadas:', sum(1 for x in novas if x[ie['numero_tarefa']] in INFORMATIVA))
