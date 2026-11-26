"""Revisão do card P1 (ata B3 x dataset ANEEL), 2026-11-24.

Confere as 14 tarefas contra os PDFs oficiais de resultado/homologação do portal de leilões
da ANEEL. Registra decisões novas (substitui_decisao_id) sem apagar as anteriores.
T0008 não muda (decisão anterior confirmada pelo PDF oficial).

Uso (na pasta Matheus):  python -I -X utf8 scripts/registrar_revisao_p1_20261124.py
Idempotente.
"""
import csv, hashlib, os, re
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
AGORA = datetime.now().astimezone().isoformat(timespec='seconds')
EXEC = 'Matheus Bernardes (Dev2), com apoio do Claude Code'
MARCA = 'revisao P1 2026-11-24'
C = 'evidencias/_compartilhado/'
API = 'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id='
DS = 'https://dadosabertos.aneel.gov.br/dataset/593537c6-9e0e-4ed9-817a-2c5d5de05147/resource/453cb742-8089-4c16-aaf2-42088b5553dc/download/resultado-leiloes-transmissao.csv'

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()
def ler(f):
    with open(f, encoding='utf-8-sig', newline='') as fh:
        r = csv.DictReader(fh, delimiter=';'); return r.fieldnames, list(r)
def gravar(f, campos, linhas):
    with open(f, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, campos, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n'); w.writeheader(); w.writerows(linhas)

# fonte: (arquivo, descrição, url, data_coleta, limitação)
F = {
    'RES2023': (C + 'S14_ANEEL_resultado_leilao_1-2023_pos-adjudicacao.pdf', 'ANEEL - Resultados do Leilão 1/2023 pós-adjudicação', API + '4977', '2026-11-24', 'Quadro-resumo oficial após a convocação das segundas colocadas.'),
    'CR12':    (C + 'S15_ANEEL_CR12_leilao_1-2023_convocacao_CTEEP.pdf', 'ANEEL/CEL - Comunicado Relevante 12 do Leilão 1/2023 (convocação CTEEP)', API + '4963', '2026-11-24', 'PDF com xref danificado; texto extraído com reconstrução.'),
    'CR13':    (C + 'S16_ANEEL_CR13_leilao_1-2023_convocacao_Rialma.pdf', 'ANEEL/CEL - Comunicado Relevante 13 do Leilão 1/2023 (convocação Rialma)', API + '4964', '2026-11-24', 'PDF com xref danificado; texto extraído com reconstrução.'),
    'AV2023':  (C + 'S17_DOU_aviso_homologacao_leilao_1-2023_lotes_1_e_8.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 1/2023 (lotes 1 e 8)', API + '4976', '2026-11-24', 'Página do DOU com outros atos.'),
    'SES2023': ('evidencias/T0001/E003_ANEEL_documento_001_2023.pdf', 'ANEEL - Resultados da sessão pública do Leilão 1/2023 (30/06/2023)', API + '4968', '2026-11-16', 'Resultado da sessão, anterior à inabilitação do Consórcio Gênesis.'),
    'RES2018': ('evidencias/T0003/E003_ANEEL_documento_004_2018.pdf', 'ANEEL - Resultados do Leilão 4/2018', API + '4299', '2026-11-16', 'Arquivo já salvo; lido hoje com pdftotext.'),
    'RES2020': ('evidencias/T0004/E003_ANEEL_documento_001_2020.pdf', 'ANEEL - Resultados do Leilão 1/2020', API + '4475', '2026-11-16', 'Arquivo já salvo na rodada anterior.'),
    'RES2019': ('evidencias/T0006/E003_ANEEL_documento_002_2019.pdf', 'ANEEL - Resultados do Leilão 2/2019', API + '4363', '2026-11-16', 'Arquivo já salvo na rodada anterior.'),
    'RES2016': (C + 'S18_ANEEL_resultado_leilao_5-2016_quadro_resumo.pdf', 'ANEEL - Resultado do Leilão 5/2016 (quadro-resumo)', API + '5877', '2026-11-24', ''),
    'RES2015': (C + 'S19_ANEEL_resultado_leilao_13-2015_1a_etapa.pdf', 'ANEEL - Resultado da 1ª etapa do Leilão 13/2015', API + '5989', '2026-11-24', 'Lotes identificados por letra.'),
    'RES2009': (C + 'S20_ANEEL_resultado_leilao_1-2009.pdf', 'ANEEL - Resultado do Leilão 1/2009', API + '2080', '2026-11-24', 'Lotes identificados por letra.'),
    'CR03':    (C + 'S21_ANEEL_CR03_leilao_7-2013_retirada_lotes.pdf', 'ANEEL/CEL - Comunicado Relevante 3 do Leilão 7/2013 (30/10/2013)', API + '2958', '2026-11-24', 'Texto com ruído de OCR do próprio PDF ("Chapadinha 11" = Chapadinha II).'),
    'RES13':   (C + 'S22_ANEEL_resultado_leilao_13-2013.pdf', 'ANEEL - Resultado do Leilão 13/2013 (13/12/2013)', API + '3003', '2026-11-24', ''),
    'RES07':   (C + 'S23_ANEEL_resultado_leilao_7-2013.pdf', 'ANEEL - Resultado do Leilão 7/2013', API + '2960', '2026-11-24', ''),
    'DS':      (C + 'S03_ANEEL_resultado-leiloes-transmissao_20261124.csv', 'ANEEL - Dados Abertos (resultado de leilões de transmissão)', DS, '2026-11-24', 'DatGeracaoConjuntoDados=2026-11-01.'),
}
for v in F.values(): assert os.path.exists(v[0]), v[0]
H = {k: sha(v[0]) for k, v in F.items()}

LIM_DS_B3 = 'O XML da sessão B3 registra o lance da sessão; ele não reflete inabilitação, convocação de segunda colocada nem correções posteriores. Prevalece o resultado oficial publicado pela ANEEL.'
T = {}

T['T0001'] = dict(st='Concluída com evidência', per='2023-06-30', un='R$/ano', valor='19600000.00 (vencedora: Rialma Administração e Participações S.A.)',
    res=('001/2023 lote 8 (LTs 230 kV Recife II - Bongi): na sessão de 30/06/2023 o lance vencedor foi do Consórcio Gênesis, R$ 19.540.000,00. '
         'O Gênesis não foi habilitado; o Comunicado Relevante 13 (23/08/2023) convocou a Rialma (CNPJ 03.932.129/0001-26), que ratificou lance de R$ 19.600.000,00. '
         'O resultado pós-adjudicação e o aviso de homologação dão o lote 8 à Rialma por R$ 19.600.000,00 (deságio 55,22%). O dataset ANEEL (R$ 19.600.000,00, Rialma) está correto.'),
    dec='Manter R$ 19.600.000,00 (dataset ANEEL). Reverter a decisão D01, que adotou o lance da sessão B3 (R$ 19.540.000,00) de um vencedor depois inabilitado.',
    pq='Resultado oficial pós-adjudicação, convocação da Rialma e aviso de homologação concordam com o dataset. ' + LIM_DS_B3,
    fontes=[('RES2023', 'p. 1, linha do lote 8', 'Lote 8 PE 259.462.836,17 43.765.445,75 19.600.000,00 24.165.445,75 55,22% ... Rialma Administração e participações S/A'),
            ('CR13', 'item i', 'fica convocada a RIALMA ... CNPJ 03.932.129/0001-26, para habilitação no Lote 8 ... Termo de Ratificação de Lance no valor de R$ 19.600.000,00'),
            ('AV2023', 'tabela de adjudicação', '8 Rialma Administração e participações S/A 03.932.129/0001-26'),
            ('SES2023', 'p. 1, linha do lote 8', 'Lote 8 ... 19.540.000,00 ... Consórcio Gênesis (resultado da sessão, superado)')],
    desc='Descartado R$ 19.540.000,00 (lance do Consórcio Gênesis, não habilitado).', lim=LIM_DS_B3,
    ac='Valor, unidade R$/ano, vencedor e CNPJ conferidos nos documentos pós-adjudicação.', prox='Nenhum.')

T['T0007'] = dict(st='Concluída com evidência', per='2023-06-30', un='R$/ano', valor='283817000.00 (vencedora: CTEEP)',
    res=('001/2023 lote 1 (Juazeiro III - Campo Formoso II - Barra II - Correntina - Arinos 2): na sessão o lance vencedor foi do Consórcio Gênesis, R$ 174.050.000,00. '
         'O Gênesis não foi habilitado; o Comunicado Relevante 12 (23/08/2023) convocou a CTEEP (CNPJ 02.998.611/0001-04). '
         'O resultado pós-adjudicação e o aviso de homologação dão o lote 1 à CTEEP por R$ 283.817.000,00 (deságio 44,85%). O dataset ANEEL (R$ 283.817.000,00, CTEEP) está correto.'),
    dec='Manter R$ 283.817.000,00 e vencedora CTEEP (dataset ANEEL). Reverter a decisão D01, que adotou R$ 174.050.000,00 da sessão B3.',
    pq='Resultado oficial pós-adjudicação, convocação da CTEEP e aviso de homologação concordam com o dataset. ' + LIM_DS_B3,
    fontes=[('RES2023', 'p. 1, linha do lote 1', 'BA/MG 3.156.824.813,17 514.588.577,22 283.817.000,00 230.771.577,22 44,85% ... CTEEP - Companhia de Transmissão de Energia Elétrica Paulista'),
            ('CR12', 'item i', 'fica convocada a CTEEP ... CNPJ 02.998.611/0001-04, para sua habilitação no Lote 1'),
            ('AV2023', 'tabela de adjudicação', '1 CTEEP - Companhia de Transmissão de Energia Elétrica Paulista 02.998.611/0001-04'),
            ('SES2023', 'p. 1, linha do lote 1', '514.588.577,22 174.050.000,00 ... 66,18% ... Consórcio Gênesis (resultado da sessão, superado)')],
    desc='Descartado R$ 174.050.000,00 (lance do Consórcio Gênesis, não habilitado).', lim=LIM_DS_B3,
    ac='Valor, vencedor e CNPJ conferidos nos documentos pós-adjudicação; o nome "CTEEP" do dataset também está correto.', prox='Nenhum.')

T['T0004'] = dict(st='Concluída com evidência', per='2020-12-17', un='R$/ano', valor='159693300.00',
    res=('001/2020 lote 2 (Neoenergia S.A.): o resultado oficial ANEEL publica RAP contratada R$ 159.693.300,00 (deságio 42,6%), igual ao dataset. '
         'O XML da sessão B3 registra R$ 159.693.000,00 (diferença de R$ 300). O vencedor é o mesmo nas duas fontes.'),
    dec='Manter R$ 159.693.300,00 (dataset ANEEL). Reverter a decisão D01, que adotou o valor do XML B3.',
    pq='Duas publicações ANEEL (resultado oficial e dataset) concordam; o PDF oficial já estava na evidência E003 da própria tarefa. ' + LIM_DS_B3,
    fontes=[('RES2020', 'quadro-resumo, linha do lote 2', '1.996.673.000 278.193.820 159.693.300 118.500.520 42,6% ... Neoenergia S.A.; quadro por vencedor: Neoenergia S.A. 159.693.300,00')],
    desc='Descartado R$ 159.693.000,00 (XML B3), isolado contra duas fontes ANEEL.',
    lim='A causa da diferença de R$ 300 no XML B3 não foi identificada; o contrato assinado não foi inspecionado (portal em HTTP 403).',
    ac='Lote, vencedor, data e unidade conferidos no PDF oficial.', prox='Opcional: conferir a RAP no contrato quando o portal voltar.')

T['T0006'] = dict(st='Concluída com evidência', per='2019-12-19', un='R$/ano', valor='123232620.00',
    res=('002/2019 lote 11 (Rio Branco I - Feijó - Cruzeiro do Sul; Consórcio LT Norte): o resultado oficial ANEEL publica RAP do edital R$ 123.232.620,00, igual ao dataset. '
         'O XML da sessão B3 registra R$ 123.232.940,00 (diferença de R$ 320).'),
    dec='Manter R$ 123.232.620,00 (dataset ANEEL). Reverter a decisão D01, que adotou o valor do XML B3.',
    pq='Resultado oficial (PDF já salvo em E003 da tarefa) e dataset concordam. ' + LIM_DS_B3,
    fontes=[('RES2019', 'quadro-resumo, linha do lote 11 e quadro do lote', 'AC 720.011.005 123.232.620 58.100.000 65.132.620 52,9% ...; RAP do Edital: 123.232.620')],
    desc='Descartado R$ 123.232.940,00 (XML B3), isolado contra duas fontes ANEEL.',
    lim='O edital/anexo do lote não foi lido; a causa da diferença no XML B3 não foi identificada.',
    ac='Lote pela descrição (Feijó/Cruzeiro do Sul), valor e unidade conferidos no PDF oficial.', prox='Nenhum.')

T['T0003'] = dict(st='Concluída com evidência', per='2018-12-20', un='R$/ano', valor='10365848.00',
    res=('004/2018 lote 15 (SE Caladinho II; Consórcio EMTEP): o PDF oficial de resultados (id 4299, que de manhã não abriu) publica RAP do edital R$ 10.365.848,00, '
         'RAP contratada R$ 4.353.000,00 e deságio 58,0%. O dataset concorda; o XML da sessão B3 registra R$ 10.365.868,00 (diferença de R$ 20).'),
    dec='Manter R$ 10.365.848,00 (dataset ANEEL).',
    pq='Resultado oficial e dataset concordam. ' + LIM_DS_B3,
    fontes=[('RES2018', 'quadro-resumo, linha do lote 15; quadro do lote 15', '15 SE 230/138 kV Caladinho II - 2 x 40 MVA ... RO 60.857.401 10.365.848 4.353.000 6.012.848 58,0% ... Consórcio EMTEP; RAP Contratada 10.365.848 (quadro de lotes)')],
    desc='Descartado R$ 10.365.868,00 (XML B3).', lim='O quadro por lote do PDF rotula como "RAP Contratada" um valor igual à RAP do edital; usado o quadro-resumo.',
    ac='Lote pela descrição (Caladinho II), data e unidade conferidos.', prox='Nenhum.')

T['T0005'] = dict(st='Concluída com evidência', per='2017-04-24', un='%', valor='31.75',
    res=('005/2016 lote 9 (Lagoa Nova II - Currais Novos II; RC Administração e Participações): o resultado oficial ANEEL publica RAP do edital R$ 16.808.750,00, '
         'RAP contratada R$ 11.471.971,00, deságio R$ 5.336.779,00 = 31,75%. O PctDesagio 0,86 do dataset está errado; RAP teto e vencedora do dataset estão corretas.'),
    dec='Corrigir o deságio de 005/2016#9 para 31,75% (fração 0,3175).',
    pq='Percentual publicado no resultado oficial e igual ao recalculado com as RAPs oficiais.',
    fontes=[('RES2016', 'quadro-resumo, linha do lote 9', 'RN 84.354.626 16.808.750,00 11.471.971,00 5.336.779,00 31,75% ... RC ADMINISTRAÇÃO E PARTICIPAÇÕES')],
    desc='Descartado 0,86 (dataset).', lim='Não se sabe de onde vem o 0,86 do dataset.',
    ac='Percentual (não fração) conferido; RAPs batem com o dataset.', prox='Nenhum.')

T['T0002'] = dict(st='Concluída com evidência', per='2009-05-08', un='%', valor='0.0557 (publicado arredondado: 0,06%)',
    res=('001/2009 lote B (CME): o resultado oficial ANEEL publica RAP do edital R$ 8.981.176,53, vencedora R$ 8.976.176,53, deságio R$ 5.000,00 e 0,06%. '
         'Confirma a decisão D01 (0,0557% calculado); o 0,87 do dataset está errado.'),
    dec='Manter a decisão D01: deságio 0,0557% (0,06% arredondado no resultado oficial; 0,05% no XML B3).',
    pq='Fonte oficial adicional confirma as RAPs e o percentual.',
    fontes=[('RES2009', 'LOTE B', '8.981.176,53 8.976.176,53 5.000,00 0,06 CME - CONSTRUÇÃO E ...')],
    desc='Descartado 0,87.', lim='Arredondamento difere entre ANEEL (0,06) e XML B3 (0,05).', ac='RAPs e percentual conferidos.', prox='Nenhum.')

T['T0009'] = dict(st='Concluída com evidência', per='2016-04-13', un='R$/ano', valor='60977444.00 (lote sem lance)',
    res=('013/2015 1ª etapa, lote N = ANEEL 14 (Xinguara 2 - Santana do Araguaia): o resultado oficial mostra o lote sem lance ("- - - -"). '
         'O valor do dataset (R$ 70.168.461,00) é a RAP teto do lote M = ANEEL 13 (Ibicoara - Poções 3, WPR), repetida na linha do lote 14. '
         'O único valor de teto para o lote N é o do XML B3 (R$ 60.977.444,00). A evidência E003 da manhã era o resultado da 2ª etapa, documento errado.'),
    dec='Manter a decisão D01 (R$ 60.977.444,00) com fundamento corrigido: o valor do dataset pertence ao lote 13.',
    pq='O resultado oficial liga 70.168.461,00 ao lote M; o dataset repete esse valor nos lotes 13 e 14.',
    fontes=[('RES2015', 'Lote M e Lote N', 'LT Ibicoara/Poções3 ... 70.168.461,00 59.590.000,00 ... WPR PARTICIPAÇÕES; Lote N LT Xinguara2/SantanaDoAraguaia - - - - -'),
            ('DS', 'linhas 288 e 290', '013/2015-1º lote 14: 70168461,00 / SEM LANCE; lote 13: 70168461,00 / 59590000,00 WPR')],
    desc='Descartado R$ 70.168.461,00 (teto do lote 13).',
    lim='O teto do lote N não aparece no resultado oficial (lote sem lance); valor apenas do XML B3. Confirmar no Anexo/edital da 1ª etapa.',
    ac='Pareamento N=14 e M=13 pela descrição; valores conferidos.', prox='Ler o anexo do edital 13/2015 (1ª etapa) do lote N para confirmar R$ 60.977.444,00.')

T['T0010'] = dict(st='Concluída com evidência', per='2016-04-13', un='R$/ano', valor='28147141.00',
    res=('013/2015 1ª etapa, lote T = ANEEL 20 (SE Rio Novo do Sul; Alupar): o resultado oficial publica RAP do edital R$ 28.147.141,00 e vencedora R$ 28.147.000,00. '
         'O dataset usou a vencedora como teto. A evidência E003 da manhã era o resultado da 2ª etapa (documento errado); a conclusão estava certa.'),
    dec='Manter a decisão D01 (R$ 28.147.141,00), agora com o documento oficial correto.',
    pq='Resultado oficial da 1ª etapa confirma o valor.',
    fontes=[('RES2015', 'Lote T', 'SE RioNovoDoSul 28.147.141,00 28.147.000,00 141,00 - ALUPAR INVESTIMENTO')],
    desc='Descartado R$ 28.147.000,00 como teto (é a RAP vencedora).', lim='', ac='Lote pela descrição, valores conferidos.', prox='Nenhum.')

for t, lote, letra, sub, novo in [('T0054', '3', 'C', 'LT 500 kV Itabirito 2 - Vespasiano 2', '013/2013 lote A (TAESA, R$ 10.990.350,00)'),
                                  ('T0039', '12', 'L', 'SE 230/138 kV Jaru', '013/2013 lote B (sem lance; dataset: NÃO LEILOADO)'),
                                  ('T0021', '13', 'M', 'LT 230 kV Imperatriz - Porto Franco C2, Coelho Neto - Chapadinha II, Miranda II - Chapadinha II, SE Chapadinha II', '013/2013 lote C (Consórcio Transmissão de Energia Brasil, R$ 16.040.000,00)'),
                                  ('T0033', '15', 'O', 'LT 230 kV Russas II - Aracati III e SE Aracati III', '013/2013 lote D (Consórcio Transmissão de Energia Brasil, R$ 7.782.507,12)')]:
    T[t] = dict(st='Concluída com evidência', per='2013-11-14', un='', valor=f'Manter 007/2013#{lote} = NÃO LEILOADO (lote {letra} retirado pelo CR 03)',
        res=(f'O Comunicado Relevante 03 do Leilão 7/2013, de 30/10/2013, retirou o lote {letra} ({sub}) "por terem sido publicados com incorreções", antes da sessão de 14/11/2013. '
             f'Por isso não há registro na sessão B3 e o "NÃO LEILOADO" do dataset está certo. As mesmas instalações voltaram no Leilão 13/2013 (13/12/2013) como {novo}. '
             'Obs.: o dataset data o 7/2013 em 2013-10-14 e o 13/2013 em 2013-11-07; os documentos oficiais dão 14/11/2013 e 13/12/2013.'),
        dec=f'Manter 007/2013#{lote} como não leiloado; motivo documentado (retirada pelo CR 03). A reoferta em 13/2013 é um evento novo, não a mesma chave.',
        pq='Ato oficial da comissão de licitação explica a ausência na sessão. Substitui a decisão D02, que não tinha a causa documentada.',
        fontes=[('CR03', 'item (i)', f'Lote {letra} ... {sub} ... serão retirados'), ('RES13', 'quadro do resultado', novo), ('RES07', 'quadro do resultado', 'lote ' + letra + ' ausente do resultado da sessão')],
        desc='Não ligar a chave 007/2013 à 013/2013: são leilões distintos.',
        lim='Datas do dataset divergem dos documentos oficiais (registrar para a curadoria).',
        ac='Letra do lote x número ANEEL pela descrição das instalações; comunicado datado antes da sessão.',
        prox='Coordenador: corrigir as datas de 007/2013 e 013/2013 no dataset/pipeline.')

assert len(T) == 13

ct, tarefas = ler('tarefas.csv'); ce, evid = ler('evidencias.csv'); cd, decs = ler('decisoes.csv'); cb, buscas = ler('buscas.csv')
def prox(lista, campo, pref):
    return max([int(m.group(1)) for x in lista if (m := re.match(re.escape(pref) + r'(\d+)$', x[campo]))], default=0) + 1
idx = {r['numero_tarefa']: r for r in tarefas}
feitas = 0
for t, s in sorted(T.items()):
    if any(d['numero_tarefa'] == t and MARCA in d['autoconferencia'] for d in decs): continue
    r = idx[t]; ant = [d for d in decs if d['numero_tarefa'] == t]
    ids, arqs, hs, locs, urls = [], [], [], [], []
    n = prox(evid, 'evidencia_id', f'Dev2-{t}-E')
    for k, loc, trecho in s['fontes']:
        arq, fonte, url, coleta, lim = F[k]; eid = f'Dev2-{t}-E{n:02d}'; n += 1
        evid.append(dict(evidencia_id=eid, numero_tarefa=t, fonte_oficial=fonte, url_documento=url, data_coleta=coleta, periodo_referencia=s['per'],
                         arquivo_relativo=arq, sha256=H[k], pagina_linha_coluna_no=loc, trecho_relevante=trecho, o_que_comprova=s['dec'], limitacoes=lim, executor=EXEC))
        ids.append(eid); arqs.append(arq); hs.append(f'{eid[-3:]}={H[k]}'); locs.append(f'{eid[-3:]}: {loc}'); urls.append(url)
    b = prox(buscas, 'busca_id', f'Dev2-{t}-B')
    buscas.append(dict(busca_id=f'Dev2-{t}-B{b:02d}', numero_tarefa=t, executor=EXEC, data_hora_fuso=AGORA, url_oficial=' | '.join(dict.fromkeys(urls)),
                       termos_pesquisados='Lista de documentos do edital (api/Edital/ListaEditais) e PDFs oficiais de resultado, homologação e comunicados; ' + r['pesquisar_por'],
                       resultado=s['res'][:400], erro_ou_impedimento='', proxima_tentativa=s['prox']))
    did = f"Dev2-{t}-D{prox(decs, 'decisao_id', f'Dev2-{t}-D'):02d}"
    decs.append(dict(decisao_id=did, numero_tarefa=t, id_origem=r['id_origem'], data_hora_fuso=AGORA, executor=EXEC, situacao=s['st'],
                     valor_anterior=ant[-1]['valor_proposto'] if ant else r['valor_a'], valor_proposto=s['valor'], unidade=s['un'], periodo_referencia=s['per'],
                     decisao=s['dec'], por_que=s['pq'], ids_evidencias=','.join(ids), alternativas_descartadas=s['desc'], limitacoes=s['lim'],
                     autoconferencia=f"{s['ac']} ({MARCA})", substitui_decisao_id=ant[-1]['decisao_id'] if ant else ''))
    r.update(status_equipe=s['st'], executor_nome=EXEC, resultado_verificado=s['res'], decisao_tomada=s['dec'], por_que_decidiu=s['pq'], valor_proposto=s['valor'],
             evidencia_url=' | '.join(dict.fromkeys(urls)), evidencia_arquivo='; '.join(dict.fromkeys(arqs)), evidencia_sha256='; '.join(hs),
             evidencia_localizador='; '.join(locs), periodo_referencia=s['per'], data_coleta=AGORA,
             impedimento_proximo_passo=s['prox'] if s['prox'] != 'Nenhum.' else 'Nenhum impedimento.', data_conclusao=AGORA,
             ids_evidencias=','.join(x for x in [r['ids_evidencias']] + ids if x), ids_decisoes=','.join(x for x in [r['ids_decisoes'], did] if x), autoconferencia=s['ac'])
    feitas += 1
gravar('tarefas.csv', ct, tarefas); gravar('evidencias.csv', ce, evid); gravar('decisoes.csv', cd, decs); gravar('buscas.csv', cb, buscas)

cm, man = ler('manifesto_entrega.csv'); mi = {m['arquivo']: m for m in man}
for a in ['buscas.csv', 'decisoes.csv', 'evidencias.csv', 'tarefas.csv', 'scripts/registrar_revisao_p1_20261124.py'] + sorted({v[0] for v in F.values()}):
    h = sha(a)
    if a in mi: mi[a]['sha256'] = h
    else: man.append(dict(arquivo=a, sha256=h))
gravar('manifesto_entrega.csv', cm, man)
print(f'tarefas registradas: {feitas}; {AGORA}')
