"""Extrai do Polímero (ANEEL) os blocos de composição societária dos CNPJs de fila_por_cnpj.csv.
Só leitura do parquet baixado em polimero/. Gera 2 arquivos auxiliares (não altera os CSVs oficiais).
Bloco de uma declaração = linha de nível 0 (sócio = CNPJ declarante) + linhas seguintes até o próximo nível 0.
"""
import csv, sys
import pandas as pd
P = 'polimero/composicao-societaria-polimero.parquet'
df = pd.read_parquet(P).reset_index(drop=True)
df['socio'] = df['NumCPFCNPJSocio'].astype(str).str.strip()
df['pai'] = df['NumCPFCNPJPaiCadeiaSocietaria'].map(lambda x: '' if pd.isna(x) else f'{int(x):014d}')
fila = list(csv.DictReader(open('fila_por_cnpj.csv', encoding='utf-8-sig'), delimiter=';'))
c87 = [r['titular_cnpj'] for r in fila]
n0 = df.index[df.NumNivelCadeiaSocietaria == 0].to_numpy()
fim = {i: (n0[k + 1] if k + 1 < len(n0) else len(df)) for k, i in enumerate(n0)}
raiz = df.loc[n0]; raiz = raiz[raiz.socio.isin(c87)]
cols = ['AnoExercicio', 'IdcTrimestreFormulario', 'NumNivelCadeiaSocietaria', 'pai', 'NomRazSocPaiCadeiaSocietaria',
        'DscTipoCadeiaSocietaria', 'socio', 'NomRazaoSocialSocio', 'PctParticipacaoNivelAcima', 'IdcPerfilSocietario',
        'DscTipoSociedade', 'DatGeracaoConjuntoDados']
ext, res = [], []
for r in fila:
    c = r['titular_cnpj']; rr = raiz[raiz.socio == c]
    if rr.empty:
        res.append([c, r['titular_nome'], r['cartao_sugerido'], 'NAO', 0, '', '', 0, '', '']); continue
    per = rr.groupby(['AnoExercicio', 'IdcTrimestreFormulario']).size()
    ult = max(per.index)
    blocos = rr[(rr.AnoExercicio == ult[0]) & (rr.IdcTrimestreFormulario == ult[1])]
    nlin = 0; ctrl = set()
    for i in blocos.index:
        b = df.loc[i:fim[i] - 1, cols]; nlin += len(b)
        for _, x in b.iterrows():
            if x.NumNivelCadeiaSocietaria == 1:
                ctrl.add(f"{x.NomRazaoSocialSocio} ({x.socio}) {x.PctParticipacaoNivelAcima}% [{x.DscTipoCadeiaSocietaria}]")
            ext.append([c] + list(x.values))
    res.append([c, r['titular_nome'], r['cartao_sugerido'], 'SIM', len(per), f'{min(per.index)[0]}T{min(per.index)[1]}',
                f'{ult[0]}T{ult[1]}', len(blocos), nlin, ' | '.join(sorted(ctrl))])
def w(path, h, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        k = csv.writer(f, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n'); k.writerow(h); k.writerows(rows)
w('polimero_resumo_por_cnpj.csv', ['titular_cnpj', 'titular_nome', 'cartao_sugerido', 'no_polimero', 'n_periodos',
  'primeiro_periodo', 'ultimo_periodo', 'blocos_no_ultimo', 'linhas_no_ultimo', 'nivel1_ultimo_periodo'], res)
w('polimero_extrato_ultimo_periodo.csv', ['titular_cnpj'] + cols, ext)
print(len(res), 'cnpjs;', sum(1 for r in res if r[3] == 'SIM'), 'no Polimero;', len(ext), 'linhas de extrato')
