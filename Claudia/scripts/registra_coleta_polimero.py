"""Registra a coleta do Polímero nos CSVs oficiais da Dev3 (buscas, evidencias, tarefas), conforme MANUAL.md.
Mecânico e conservador: NÃO decide grupo, NÃO escreve decisoes.csv, NÃO usa 'Concluída'/'Não comprovado',
NÃO toca em autoconferencia. Marca as tarefas mapeadas como 'Em pesquisa'. Aborta se buscas.csv já tiver linhas."""
import csv, io, sys, hashlib, datetime as dt
import pandas as pd
EXEC = 'Cláudia Rodrigues (coleta assistida por Claude Code)'
PAR = 'evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet'
URL = 'https://dadosabertos.aneel.gov.br/dataset/cb79864b-0cfd-475a-8b7a-f8f23d86cf31/resource/958af64f-863b-4557-a404-5729c4a06a09/download/composicao-societaria-polimero.parquet'
COLETA = '2026-11-16T17:09:05-03:00'
AGORA = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).isoformat(timespec='seconds')
HOJE = AGORA[:10]
def lerc(p):
    t = open(p, 'rb').read().decode('utf-8-sig')
    return list(csv.reader(io.StringIO(t, newline=''), delimiter=';'))
def escrever(p, rows):
    o = io.StringIO(); csv.writer(o, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(rows)
    open(p, 'wb').write(b'\xef\xbb\xbf' + o.getvalue().encode('utf-8'))
busc = lerc('buscas.csv'); evid = lerc('evidencias.csv'); tar = lerc('tarefas.csv')
assert len(busc) == 1 and len(evid) == 1, 'buscas/evidencias já têm linhas: abortar'
sha = hashlib.sha256(open(PAR, 'rb').read()).hexdigest()
assert sha == 'a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24'
df = pd.read_parquet(PAR).reset_index(drop=True)
df['socio'] = df['NumCPFCNPJSocio'].astype(str).str.strip()
n0 = df.index[df.NumNivelCadeiaSocietaria == 0].to_numpy()
fim = {i: (n0[k + 1] if k + 1 < len(n0) else len(df)) for k, i in enumerate(n0)}
fila = list(csv.DictReader(open('fila_por_cnpj.csv', encoding='utf-8-sig'), delimiter=';'))
H = tar[0]; ix = {c: i for i, c in enumerate(H)}
T = {r[0]: r for r in tar[1:]}
bn = en = 0; resumo = []
for f in fila:
    c = f['titular_cnpj']
    ts = sorted(set(f['tarefas_A'].split() + f['tarefas_C'].split() + f['tarefas_D'].split()))
    rr = df.loc[n0][df.loc[n0].socio == c]
    if rr.empty:
        res = f'Sem ocorrência: CNPJ {c} não consta em NumCPFCNPJSocio nem em NumCPFCNPJPaiCadeiaSocietaria ({len(df)} linhas, todos os períodos; arquivo de 2026-10-27).'
        prox = 'Consultar SIGET, atos ANEEL (CEDOC) e CVM FRE pelo CNPJ exato; só então decidir Não comprovado. Nome parecido não vale.'
        per_ref = ''; loc = ''; ctrl = ''
    else:
        per = sorted(set(zip(rr.AnoExercicio, rr.IdcTrimestreFormulario))); ult = per[-1]
        bl = rr[(rr.AnoExercicio == ult[0]) & (rr.IdcTrimestreFormulario == ult[1])]
        per_ref = f'{ult[0]}T{ult[1]}'
        loc = '; '.join(f'linhas {i}-{fim[i]-1} (índice 0-based; nível 0 = declaração)' for i in bl.index)
        ctrl = []
        for i in bl.index:
            for _, x in df.loc[i:fim[i] - 1].iterrows():
                if x.NumNivelCadeiaSocietaria == 1:
                    ctrl.append(f"{x.NomRazaoSocialSocio} ({x.socio}) {x.PctParticipacaoNivelAcima}% [{x.DscTipoCadeiaSocietaria}]")
        ctrl = ' | '.join(ctrl)
        res = f'Encontrado: {len(per)} período(s) com declaração; último {per_ref} com {len(bl)} bloco(s).'
        prox = ''
    for t in ts:
        bn += 1
        busc.append([f'B{bn:04d}', t, EXEC, AGORA, URL,
                     f'CNPJ {c} em NumCPFCNPJSocio e NumCPFCNPJPaiCadeiaSocietaria, todos os AnoExercicio/IdcTrimestreFormulario (filtro local no parquet oficial baixado em {COLETA})',
                     res, '' if not rr.empty else 'Sem ocorrência no Polímero', prox])
        r = T[t]; outros = ' '.join(x for x in ts if x != t)
        r[ix['status_equipe']] = 'Em pesquisa'; r[ix['executor_nome']] = 'Cláudia Rodrigues'
        r[ix['data_inicio']] = HOJE; r[ix['data_coleta']] = HOJE; r[ix['ids_relacionados']] = outros
        if not rr.empty:
            en += 1; eid = f'Dev3-{t}-E01'
            evid.append([eid, t, 'ANEEL_POLIMERO', URL, COLETA, per_ref, PAR, sha, loc, ctrl,
                         f'O CNPJ {c} consta no Polímero com declaração no período {per_ref}; trecho = sócios de nível 1 do bloco.',
                         'Dado bruto, não é conclusão. Não decide grupo nem controle final; exige análise humana da cadeia (controle compartilhado × minoritário, nomes divergentes, vários blocos). Arquivo compartilhado entre tarefas do mesmo CNPJ.', EXEC])
            r[ix['periodo_referencia']] = per_ref; r[ix['evidencia_url']] = URL; r[ix['evidencia_arquivo']] = PAR
            r[ix['evidencia_sha256']] = sha; r[ix['evidencia_localizador']] = loc; r[ix['ids_evidencias']] = eid
            r[ix['impedimento_proximo_passo']] = 'Aguardando análise humana da cadeia de controle e decisão (grupo/papel ou Não comprovado). Nenhuma conclusão registrada.'
        else:
            r[ix['impedimento_proximo_passo']] = prox
escrever('buscas.csv', busc); escrever('evidencias.csv', evid); escrever('tarefas.csv', [H] + list(T.values()) if False else tar)
print('buscas', bn, 'evidencias', en, 'tarefas alteradas', bn)
