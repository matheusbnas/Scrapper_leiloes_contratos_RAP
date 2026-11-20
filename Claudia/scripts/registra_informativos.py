"""Completa os 12 informativos (T0704-T0715) conforme MANUAL.md: buscas, evidencias e campos de evidencia em tarefas.csv.
Mecânico: NÃO altera status, resultado, decisão, autoconferencia; NÃO escreve decisoes.csv. Só acrescenta linhas em buscas/evidencias."""
import csv, io, hashlib, json, datetime as dt
import pandas as pd
EXEC = 'Cláudia Rodrigues (coleta assistida por Claude Code)'
PAR = 'evidencias/_compartilhado/E_POLIMERO_composicao-societaria_2026-10-27.parquet'
URL_POL = 'https://dadosabertos.aneel.gov.br/dataset/cb79864b-0cfd-475a-8b7a-f8f23d86cf31/resource/958af64f-863b-4557-a404-5729c4a06a09/download/composicao-societaria-polimero.parquet'
URL_CVM = 'https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/FRE/DADOS/fre_cia_aberta_2026.zip'
CVM = 'cvm/2026/fre_cia_aberta_participacao_sociedade_2026.csv'
COLETA_POL = '2026-11-16T17:09:05-03:00'
COLETA_CVM = '2026-11-16'
AGORA = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).isoformat(timespec='seconds')
def lerc(p):
    return list(csv.reader(io.StringIO(open(p, 'rb').read().decode('utf-8-sig'), newline=''), delimiter=';'))
def escrever(p, rows):
    o = io.StringIO(); csv.writer(o, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(rows)
    open(p, 'wb').write(b'\xef\xbb\xbf' + o.getvalue().encode('utf-8'))
busc = lerc('buscas.csv'); evid = lerc('evidencias.csv'); tar = lerc('tarefas.csv')
assert len(busc) == 205 and len(evid) == 169, 'estado inesperado: já rodou?'
sha_pol = hashlib.sha256(open(PAR, 'rb').read()).hexdigest()
assert sha_pol == 'a9eb9431de08902b2a197459dd352b4f7c83a2175b4b065d57f544f9e6108a24'
sha_cvm = hashlib.sha256(open(CVM, 'rb').read()).hexdigest()
linhas = open(CVM, 'rb').read().decode('latin-1').split('\r\n')
hdr = linhas[0].split(';')
df = pd.read_parquet(PAR).reset_index(drop=True)
df['socio'] = df['NumCPFCNPJSocio'].astype(str).str.strip()
n0 = df.index[df.NumNivelCadeiaSocietaria == 0].to_numpy()
fim = {i: (n0[k + 1] if k + 1 < len(n0) else len(df)) for k, i in enumerate(n0)}
H = tar[0]; ix = {c: i for i, c in enumerate(H)}; T = {r[0]: r for r in tar[1:]}
bn = len(busc) - 1
for n in range(704, 716):
    t = f'T{n:04d}'
    d = json.load(open(f'dados/{t}.json', encoding='utf-8'))['registro_original']
    c = d['objeto']; ln = int(d['localizador_a'].split('linha ')[1])
    r = linhas[ln - 1].split(';')
    assert r[7].replace('.', '').replace('/', '').replace('-', '') == c, (t, 'linha CVM não bate')
    part = r[hdr.index('Participacao_Emissor')]; emp = r[0]; nome = r[4]; razao = r[6]; dref = r[1]
    # busca 1: CVM
    bn += 1
    busc.append([f'B{bn:04d}', t, EXEC, AGORA, URL_CVM, f'CNPJ {c} em CNPJ (coluna 8) de fre_cia_aberta_participacao_sociedade_2026.csv, linha {ln} indicada na ficha',
                 f'Encontrado: {nome} ({emp}) declara {float(part):.1f}% em {razao} ({c}); Data_Referencia {dref}.', '', ''])
    # busca 2: Polímero
    rr = df.loc[n0][df.loc[n0].socio == c]
    bn += 1
    if rr.empty:
        busc.append([f'B{bn:04d}', t, EXEC, AGORA, URL_POL, f'CNPJ {c} em NumCPFCNPJSocio e NumCPFCNPJPaiCadeiaSocietaria, todos os períodos (filtro local no parquet oficial baixado em {COLETA_POL})',
                     f'Sem ocorrência: CNPJ {c} não consta no Polímero ({len(df)} linhas, arquivo de 2026-10-27).', 'Sem ocorrência no Polímero',
                     'Alerta informativo: Polímero segue como base e nenhum grupo é atribuído; consultar SIGET/CEDOC só se houver decisão futura.'])
        loc_pol = None
    else:
        per = sorted(set(zip(rr.AnoExercicio, rr.IdcTrimestreFormulario))); ult = per[-1]
        bl = rr[(rr.AnoExercicio == ult[0]) & (rr.IdcTrimestreFormulario == ult[1])]
        per_ref = f'{ult[0]}T{ult[1]}'
        loc_pol = '; '.join(f'linhas {i}-{fim[i]-1} (índice 0-based; nível 0 = declaração)' for i in bl.index)
        ctrl = []
        for i in bl.index:
            for _, x in df.loc[i:fim[i] - 1].iterrows():
                if x.NumNivelCadeiaSocietaria == 1:
                    ctrl.append(f"{x.NomRazaoSocialSocio} ({x.socio}) {x.PctParticipacaoNivelAcima}% [{x.DscTipoCadeiaSocietaria}]")
        busc.append([f'B{bn:04d}', t, EXEC, AGORA, URL_POL, f'CNPJ {c} em NumCPFCNPJSocio e NumCPFCNPJPaiCadeiaSocietaria, todos os períodos (filtro local no parquet oficial baixado em {COLETA_POL})',
                     f'Encontrado: {len(per)} período(s) com declaração; último {per_ref} com {len(bl)} bloco(s).', '', ''])
    # evidências
    e1 = f'Dev3-{t}-E01'; ids = [e1]
    evid.append([e1, t, 'CVM_FRE', URL_CVM, COLETA_CVM, f'FRE 2026 (Data_Referencia {dref})', CVM, sha_cvm,
                 f'linha {ln} (1-based, contando o cabeçalho); colunas CNPJ_Companhia, Razao_Social, CNPJ, Participacao_Emissor',
                 f'{nome} ({emp}) declara Participacao_Emissor = {float(part):.1f}% em {razao} ({c})',
                 'Comprova o alerta: o FRE declara participação ≥ 50% no titular.',
                 'Não prova controle nem grupo; o FRE não atribui grupo. O arquivo é o CSV extraído do zip oficial fre_cia_aberta_2026.zip (zip original não está no pacote; SHA256 é do CSV).', EXEC])
    if loc_pol:
        e2 = f'Dev3-{t}-E02'; ids.append(e2)
        evid.append([e2, t, 'ANEEL_POLIMERO', URL_POL, COLETA_POL, per_ref, PAR, sha_pol, loc_pol, ' | '.join(ctrl),
                     f'O CNPJ {c} consta no Polímero com declaração no período {per_ref}; trecho = sócios de nível 1 do bloco.',
                     'Dado bruto; Polímero é a base. Não decide grupo nem controle final. Arquivo compartilhado entre tarefas.', EXEC])
    row = T[t]
    row[ix['data_coleta']] = COLETA_CVM; row[ix['evidencia_url']] = URL_CVM; row[ix['evidencia_arquivo']] = CVM
    row[ix['evidencia_sha256']] = sha_cvm; row[ix['evidencia_localizador']] = f'linha {ln} (1-based, com cabeçalho)'
    row[ix['periodo_referencia']] = f'FRE 2026 (Data_Referencia {dref})'; row[ix['ids_evidencias']] = ' '.join(ids)
escrever('buscas.csv', busc); escrever('evidencias.csv', evid); escrever('tarefas.csv', tar)
print('buscas', len(busc) - 1, 'evidencias', len(evid) - 1)
