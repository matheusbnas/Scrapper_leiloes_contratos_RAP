"""Etapa 3 (Dev2), revisão de 2026-11-28: cadeia do lote, completude e alertas RI x SIGET.

Substitui as decisões genéricas da rodada 2026-11-25 (script registrar_etapa3_20261125.py)
pelas conclusões com evidência:
  - 46 lotes reais ligados ao contrato pelo objeto (S03 x S01), com assinatura posterior (S02)
    e vencedor conferido no aviso de homologação/adjudicação (S29-S34);
  - 2 lotes sem contrato próprio, cujo objeto foi leiloado de novo;
  - 14 lotes "005/2015#B3:xx" que são, na verdade, lotes do Leilão 1/2024;
  - 15 tarefas de completude e 5 alertas RI x SIGET.

Uso (na pasta Matheus):  python -I -X utf8 scripts/registrar_etapa3_20261128.py
Idempotente: não duplica linhas se já houver decisão desta rodada para a tarefa.
"""
import csv, hashlib, json, os, re, zipfile, xml.etree.ElementTree as ET
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
AGORA = datetime.now().astimezone().isoformat(timespec='seconds')
HOJE = AGORA[:10]
EXEC = 'Matheus Bernardes (Dev2), com apoio do Claude Code'
RODADA = 'rodada 2026-11-28'
C = 'evidencias/_compartilhado/'
API = 'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id='


def sha(p):
    with open(p, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest().upper()


def ler(f):
    with open(f, encoding='utf-8-sig', newline='') as fh:
        r = csv.DictReader(fh, delimiter=';')
        return r.fieldnames, list(r)


def gravar(f, campos, linhas):
    with open(f, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, campos, delimiter=';', quoting=csv.QUOTE_ALL, lineterminator='\r\n')
        w.writeheader(); w.writerows(linhas)


# ---------------- fontes oficiais ----------------
FONTES = {
    'S01': (C + 'S01_ANEEL_contratos-de-transmissao_listagem.xlsx', 'ANEEL - listagem oficial de contratos de transmissão',
            'https://antigo.aneel.gov.br/web/guest/contratos-de-transmissao', '2026-11-16',
            'Cópia da planilha exportada da listagem ANEEL; inclui contratos até 022/2026.'),
    'S02': (C + 'S02_ANEEL_SIGET_contrato-agente_20261124.csv', 'ANEEL - Dados Abertos SIGET (Contrato Agente)',
            'https://dadosabertos.aneel.gov.br/dataset/beefe870-7452-4830-a7b0-6611e3d5eff6/resource/60e111c3-6ee1-412e-abe3-bc15af897537/download/siget-contrato-agente.csv', '2026-11-24',
            'DatGeracaoConjuntoDados=2026-11-24; arquivo em latin-1.'),
    'S03': (C + 'S03_ANEEL_resultado-leiloes-transmissao_20261124.csv', 'ANEEL - Dados Abertos (resultado de leilões de transmissão)',
            'https://dadosabertos.aneel.gov.br/dataset/593537c6-9e0e-4ed9-817a-2c5d5de05147/resource/453cb742-8089-4c16-aaf2-42088b5553dc/download/resultado-leiloes-transmissao.csv', '2026-11-24',
            'DatGeracaoConjuntoDados=2026-11-01; alguns NomEmpreendimento vêm truncados ou repetidos na origem.'),
    'S06': (C + 'S06_ANEEL_API_editais_2024_20261124.json', 'ANEEL - API do portal de leilões (lista de editais 2024)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2024&TipoRamo=1', '2026-11-24', 'Inclui DescricaoEmpreendimento do Leilão 1/2024 por lote.'),
    'XML': ('evidencias/T0001/E002_ANEEL_sessoes_leiloes.json', 'ANEEL - API de sessões de leilões finalizados (XML B3)',
            'https://leilao.aneel.gov.br/api/LeilaoFinalizados/DadosLeilao', '2026-11-16', 'Arquivo já salvo na rodada anterior (T0001/E002).'),
    'S24': (C + 'S24_ANEEL_resultado_leilao_005-2015.pdf', 'ANEEL - resultado oficial do Leilão 5/2015',
            API + '6082', '2026-11-26', 'Quadro-resumo de 1 página.'),
    'S27': (C + 'S27_ANEEL_resultado_leilao_004-2008.pdf', 'ANEEL - resultado oficial do Leilão 4/2008',
            API + '1836', '2026-11-26', 'Quadro-resumo de 3 páginas.'),
    'S28': (C + 'S28_RI_TAESA_concessoes.html', 'TAESA - página oficial de RI, Concessões',
            'https://ri.taesa.com.br/sobre-a-taesa/concessoes/', '2026-11-26',
            'O endereço antigo /a-taesa/concessoes/ redireciona (HTTP 301) para este. Conteúdo conferido igual ao baixado em 2026-11-28.'),
    'S29': (C + 'S29_ANEEL_aviso_adjudicacao_leilao_1-2004.pdf', 'ANEEL - Aviso de Adjudicação do Leilão 1/2004',
            API + '851', HOJE, 'Brasília, 04/10/2004. PDF só com imagem (página digitalizada de cabeça para baixo), conferido visualmente; não publica CNPJ.'),
    'S30': (C + 'S30_DOU_aviso_adjudicacao_leilao_4-2008.pdf', 'ANEEL/DOU - Aviso de Adjudicação do Leilão 4/2008',
            API + '1806', HOJE, 'DOU nº 132, 11/07/2008, seção 3; página com outros atos; não publica CNPJ.'),
    'S31': (C + 'S31_DOU_aviso_homologacao_leilao_1-2009.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação do Leilão 1/2009',
            API + '2082', HOJE, 'DOU nº 114, 18/06/2009, seção 3, p. 102; publica a composição dos consórcios, sem CNPJ.'),
    'S32': (C + 'S32_DOU_aviso_homologacao_leilao_13-2015_1a_etapa.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação do Leilão 13/2015 (1ª etapa)',
            API + '5993', HOJE, 'DOU nº 107, 07/06/2016, seção 3, p. 120; publica a composição dos consórcios, sem CNPJ.'),
    'S33': (C + 'S33_DOU_aviso_homologacao_leilao_5-2015.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação do Leilão 5/2015',
            API + '6062', HOJE, 'DOU nº 14, 21/01/2016, seção 3, p. 98; publica a composição dos consórcios, sem CNPJ.'),
    'S34': (C + 'S34_DOU_aviso_homologacao_leilao_1-2024.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação do Leilão 1/2024',
            API + '5135', HOJE, 'Brasília, 14/05/2024; publica o CNPJ do vencedor de cada lote.'),
    'S35': (C + 'S35_ANEEL_API_editais_2004_20261128.json', 'ANEEL - API do portal de leilões (lista de editais 2004)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2004&TipoRamo=1', HOJE, 'Origem do IdMidia 851 (Leilão 1/2004).'),
    'S36': (C + 'S36_ANEEL_API_editais_2008_20261128.json', 'ANEEL - API do portal de leilões (lista de editais 2008)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2008&TipoRamo=1', HOJE, 'Origem dos IdMidia 1806 e 1836 (Leilão 4/2008).'),
    'S37': (C + 'S37_ANEEL_API_editais_2009_20261128.json', 'ANEEL - API do portal de leilões (lista de editais 2009)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2009&TipoRamo=1', HOJE, 'Origem do IdMidia 2082 (Leilão 1/2009).'),
    'S38': (C + 'S38_ANEEL_API_editais_2015_20261128.json', 'ANEEL - API do portal de leilões (lista de editais 2015)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2015&TipoRamo=1', HOJE, 'Origem dos IdMidia 5993, 6062 e 6082 (Leilões 13/2015 1ª etapa e 5/2015).'),
}
for k, v in FONTES.items():
    assert os.path.exists(v[0]), v[0]
HASH = {k: sha(v[0]) for k, v in FONTES.items()}


# ---------------- localizadores ----------------
def linhas_xlsx(p):
    z = zipfile.ZipFile(p); ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    ss = [''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns)]
    out, todas = {}, []
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).find('m:sheetData', ns).findall('m:row', ns):
        vals = []
        for c in r.findall('m:c', ns):
            v = c.find('m:v', ns); x = v.text if v is not None else ''
            if c.get('t') == 's': x = ss[int(x)]
            vals.append(x)
        todas.append((int(r.get('r')), vals))
        if len(vals) > 2 and vals[2]:
            out.setdefault(vals[0], (int(r.get('r')), vals))
    return out, todas


XL, XL_TODAS = linhas_xlsx(FONTES['S01'][0])
SIG = {}
with open(FONTES['S02'][0], encoding='latin1', newline='') as fh:
    for n, r in enumerate(csv.DictReader(fh, delimiter=';'), start=2):
        SIG[r['NumCnaCcd']] = (n, r)
RES = {}
with open(FONTES['S03'][0], encoding='latin1', newline='') as fh:
    for n, r in enumerate(csv.DictReader(fh, delimiter=';'), start=2):
        RES[(re.sub(r'[^0-9/\-]', '', r['NumLeilao']).rstrip('-'), r['NumLoteLeilao'])] = (n, r)


def limpa(s, n=300):
    return s.replace('_x000D_', '').replace('\n', ' ').strip()[:n]


def xl(c):
    n, v = XL[c]
    return f'FirstSheet!A{n}:F{n}', f'{v[0]} | {v[1]} | {limpa(v[2])} | {v[3]} | vigente até {v[4]}'


def sg(c):
    n, r = SIG[c]
    return (f'linha {n} (NumCnaCcd={c})',
            f"IdeCcd={r['IdeCcd']}; NumCnaCcd={c}; DatAsnCcd={r['DatAsnCcd']}; DatFimCcd={r['DatFimCcd']}; NumCNPJ={r['NumCNPJ']}; DscRazaoSocial={r['DscRazaoSocial']}")


def rs(leilao, lote):
    n, r = RES[(leilao, lote)]
    return (f'linha {n} (NumLeilao={r["NumLeilao"]}; NumLoteLeilao={lote})',
            f"DatLeilao={r['DatLeilao']}; NomVencedorLeilao={r['NomVencedorLeilao'].strip()}; VlrRAPVencedorLeilao={r['VlrRAPVencedorLeilao']}; NomEmpreendimento={r['NomEmpreendimento'][:300]}")


def rap(leilao, lote):
    return float(RES[(leilao, lote)][1]['VlrRAPVencedorLeilao'].replace('.', '').replace(',', '.'))


# ---------------- avisos de homologação/adjudicação ----------------
# lote ANEEL n = letra chr(64 + n) do edital (A=1, B=2, ...). Para 4/2008 e 1/2009 a RAP do aviso
# é conferida contra o S03 (assert abaixo), o que valida a correspondência letra x número.
AVISO = {
    '001/2004': ('S29', {
        1: ('Elecnor S.A.', 98747358.00), 2: ('Consórcio Uirapuru (Copel Participações, Eletrosul - líder, Cymi e Santa Rita Comércio e Engenharia)', 14376000.00),
        3: ('Consórcio Gralha Azul (Copel Participações - líder, e Eletrosul)', 11068081.00), 4: ('Isolux Wat S.A.', 34500000.00),
        5: ('Consórcio Centro Oeste de Minas (Furnas e Cemig - líder)', 8160000.00),
        6: ('Consórcio Sudeste de Minas (Furnas, Orteng, Cemig e Cia Técnica de Engenharia Elétrica - líder)', 11700000.00),
        7: ('Furnas Centrais Elétricas S.A.', 8840184.00), 8: ('Companhia Hidro Elétrica do São Francisco - Chesf', 6396828.00),
        9: ('Companhia Hidro Elétrica do São Francisco - Chesf', 3584940.00), 10: ('Isolux Wat S.A.', 43711286.00),
        11: ('Consórcio Caburé (Schahin Engenharia - líder, Engevix e Eletrosul)', 39399996.00)}),
    '004/2008': ('S30', {
        1: ('ISOLUX INGENIERIA S.A.', 74300000.00), 2: ('ISOLUX INGENIERIA S.A.', 71880000.00),
        3: ('CONSÓRCIO AMAZONAS (Eletronorte - líder, Chesf, Abengoa Concessões Brasil Holding e FIP Brasil Energia)', 101607568.50),
        4: ('CONSÓRCIO TBE CENTRO-OESTE (Empresa Amazonense de Transmissão de Energia - líder, e Cemig GT)', 25950000.00),
        5: ('CTEEP', 6103621.00), 6: ('CTEEP', 3674900.00), 7: ('CHESF', 2980000.00), 8: ('CTEEP', 10321740.00),
        9: ('CTEEP', 6616070.00), 10: ('ELECNOR TRANSMISSÃO DE ENERGIA S.A.', 4970000.00), 11: ('CTEEP', 2622492.00),
        12: ('ELECNOR TRANSMISSÃO DE ENERGIA S.A.', 4541071.00)}),
    '001/2009': ('S31', {
        1: ('CONSÓRCIO CEEE-GT/PROCABLE (Procable 80%; CEEE GT 20%)', 5225088.00), 2: ('CME - CONSTRUÇÃO E MANUTENÇÃO ELECTROMECÂNICA S.A.', 8976176.53),
        3: ('CONSÓRCIO PORTO VELHO - JAURU (Eletronorte 49%; Abengoa 25,5%; CTEEP 25,5%)', 42688000.00),
        4: ('CONSÓRCIO PORTO VELHO - RIO BRANCO (Eletronorte 49%; Abengoa 25,5%; CTEEP 25,5%)', 24400000.00),
        5: ('CONSÓRCIO JAURU - CUIABÁ (Eletronorte 49%; Alupar 31%; Bimetal 15%; CTEEP 5%)', 27516000.00), 6: ('CHESF', 15899220.00),
        7: ('CONSÓRCIO TRANSENERGIA (J. Malucelli 25,5%; Furnas 49%; Delta 25,5%)', 8174000.00), 8: ('ETEP - EMPRESA PARAENSE DE TRANSMISSÃO DE ENERGIA S.A.', 8322900.00),
        9: ('CTEEP', 21804000.00), 10: ('COPEL GERAÇÃO E TRANSMISSÃO S.A.', 7315519.00),
        11: ('CONSÓRCIO TRANSENERGIA (J. Malucelli 25,5%; Furnas 49%; Delta 25,5%)', 7577424.00), 12: ('CHESF', 4868436.00)}),
    '013/2015-1': ('S32', {
        3: ('State Grid Brazil Holding S.A.', None), 5: ('WPR Participações Ltda.', None), 6: ('Consórcio KV-LT (MPE Engenharia 90%; Kavom Energia 10%)', None),
        9: ('Alupar Investimento S.A.', None), 13: ('WPR Participações Ltda.', None), 15: ('State Grid Brazil Holding S.A.', None),
        17: ('Consórcio Braferpower (Brafer 51%; CEEE Power Brazil Holding 1%; Ceepower Co 48%)', None),
        23: ('Consórcio MPE-KV (MPE Engenharia 75%; Kavom Energia 25%)', None), 24: ('Consórcio Geogroup (Geo Energia Soluções 50% e Geo Projetos Engenharia)', None)}),
    '005/2015': ('S33', {
        5: ('Copel Geração e Transmissão S.A.', None), 7: ('Planova Planejamento e Construções S.A.', None),
        12: ('CONSÓRCIO FIRMINÓPOLIS (Cel Engenharia 51%; Celg Geração e Transmissão 49%)', None)}),
}
for lei, (_, lotes) in AVISO.items():
    for n, (_, v) in lotes.items():
        if v is not None:
            assert abs(v - rap(lei, str(n))) < 0.01, (lei, n, v, rap(lei, str(n)))

AVISO_2024 = {  # S34: lote -> (vencedor, CNPJ)
    1: ('Centrais Elétricas do Norte do Brasil S.A.', '00.357.038/0001-16'), 2: ('EDP - Energias do Brasil S.A.', '03.983.431/0001-03'),
    3: ('Centrais Elétricas do Norte do Brasil S.A.', '00.357.038/0001-16'), 4: ('FIP Development Fund Warehouse', '15.320.940/0001-35'),
    5: ('Centrais Elétricas do Norte do Brasil S.A.', '00.357.038/0001-16'), 6: ('FIP Development Fund Warehouse', '15.320.940/0001-35'),
    8: ('Brasiluz Eletrificação e Eletrônica Ltda.', '18.680.121/0001-97'), 9: ('Centrais Elétricas do Norte do Brasil S.A.', '00.357.038/0001-16'),
    10: ('Cox Brasil S.A.', '22.074.486/0001-45'), 11: ('Consórcio Paraná IV (líder Interalli Holding e Participações Ltda.)', '34.024.048/0001-51 (líder)'),
    12: ('Energisa Transmissão de Energia S.A.', '28.201.130/0001-01'), 13: ('EDP - Energias do Brasil S.A.', '03.983.431/0001-03'),
    14: ('FIP Development Fund Warehouse', '15.320.940/0001-35'), 15: ('Consórcio Olympus XVII (líder Alupar Investimento S.A.)', '08.364.948/0001-38 (líder)'),
}

LIM_CNPJ = ('O aviso de homologação/adjudicação deste leilão não publica CNPJ; o vencedor fica identificado pelo nome e pela composição do consórcio, '
            'e o titular do contrato pelo CNPJ do SIGET (mesmo tratamento de T0174).')
LIM_CONTRATO = 'Cláusula do objeto do contrato assinado não inspecionada visualmente: portal de contratos/CEDOC em HTTP 403 nas rodadas anteriores (não contornado).'

TAREFAS = {}


def aviso_fonte(leilao, lote):
    k, lotes = AVISO[leilao]
    venc, v = lotes[int(lote)]
    letra = chr(64 + int(lote))
    trecho = f'LOTE {letra}: {venc}' + (f'; RAP R$ {v:,.2f}/ano'.replace(',', 'X').replace('.', ',').replace('X', '.') if v else '')
    return (k, f'adjudicação, LOTE {letra} (= lote ANEEL {lote})', trecho), venc


# ---------------- cadeia do lote: lote -> contrato ----------------
def cadeia(t, leilao, lote, contrato, extra='', ressalva=''):
    _, rr = RES[(leilao, lote)]
    _, sr = SIG[contrato]
    chave = f'{rr["NumLeilao"]}#{lote}'
    fav, venc = aviso_fonte(leilao, lote)
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'{chave} ({rr["DatLeilao"]}): o aviso de homologação/adjudicação confirma o vencedor {venc}. '
                   f'O contrato {contrato} ({sr["DscRazaoSocial"]}, CNPJ {sr["NumCNPJ"]}, assinado em {sr["DatAsnCcd"]}) tem, na listagem oficial ANEEL, '
                   f'o objeto "{limpa(XL[contrato][1][2], 180)}", o mesmo do lote: "{rr["NomEmpreendimento"][:180]}". {extra}').strip(),
        decisao=f'Ligar o lote {chave} ao contrato {contrato}.',
        porque=('Objeto do contrato (S01) e do lote (S03) coincidem; assinatura (S02) posterior ao leilão; nenhum outro lote anterior à assinatura tem o mesmo objeto. '
                'Mesmo método de T0016/T0024/T0035. ' + ressalva).strip(),
        valor=contrato, unidade='contrato de concessão', periodo=rr['DatLeilao'],
        fontes=[fav, ('S03', *rs(leilao, lote)), ('S01', *xl(contrato)), ('S02', *sg(contrato))],
        descartadas='Não ligar por nome do vencedor/SPE nem por grupo econômico. Contratos com objeto parecido descartados por circuito, data ou objeto diferente.',
        limites=(LIM_CNPJ + ' ' + LIM_CONTRATO + (' ' + ressalva if ressalva else '')).strip(),
        autoconf=f'Lote, data e objeto conferidos em S03; vencedor no aviso ({fav[0]}); contrato, objeto, titular e assinatura em S01/S02.',
        proximo='Quando o portal de contratos voltar, conferir a cláusula primeira do contrato.')


# 005/2015
cadeia('T0275', '005/2015', '12', '008/2016')
cadeia('T0276', '005/2015', '5', '006/2016')
cadeia('T0277', '005/2015', '7', '007/2016', extra='A listagem do contrato diz "LT 500 kV entre as subestações Jauru e Cuiabá, em circuito simples"; o lote e o aviso falam em "C2".',
       ressalva='O texto do contrato na listagem não numera o circuito; o C1 Jauru-Cuiabá é do 001/2009#5 (contrato 023/2009, TME).')
# 013/2015 1ª etapa
cadeia('T0345', '013/2015-1', '13', '015/2016')
cadeia('T0346', '013/2015-1', '15', '016/2016')
cadeia('T0347', '013/2015-1', '17', '018/2016')
cadeia('T0348', '013/2015-1', '23', '021/2016')
cadeia('T0349', '013/2015-1', '24', '022/2016', extra='O contrato 010/2016 (PRTE) também cita Paranaíta, mas é a LT 500 kV Paranaíta-Cláudia-Paranatinga-Ribeirãozinho (lote 3); descartado.')
cadeia('T0350', '013/2015-1', '3', '010/2016')
cadeia('T0351', '013/2015-1', '5', '011/2016')
cadeia('T0352', '013/2015-1', '6', '012/2016')
cadeia('T0353', '013/2015-1', '9', '013/2016', extra='O aviso descreve o LOTE I como "LT 230 kV João Câmara II - João Câmara III C1 e C2, CD; SE 500 kV João Câmara III".',
       ressalva='A listagem do contrato cita só a LT João Câmara II - João Câmara III (CD); a SE João Câmara III não aparece no texto resumido.')
# 001/2009
cadeia('T0098', '001/2009', '1', '019/2009')
cadeia('T0103', '001/2009', '3', '021/2009')
cadeia('T0104', '001/2009', '4', '022/2009', extra='O aviso chama o vencedor de "Consórcio Porto Velho - Rio Branco"; o dataset S03 repete o nome do lote 3 ("Porto Velho - Jauru"). Mesma composição.')
cadeia('T0105', '001/2009', '5', '023/2009')
cadeia('T0106', '001/2009', '6', '017/2009')
cadeia('T0107', '001/2009', '7', '024/2009')
cadeia('T0108', '001/2009', '8', '025/2009')
cadeia('T0109', '001/2009', '9', '026/2009')
cadeia('T0099', '001/2009', '10', '027/2009')
cadeia('T0100', '001/2009', '11', '028/2009')
cadeia('T0101', '001/2009', '12', '018/2009', extra='Circuito C2. O C1 Eunápolis - Teixeira de Freitas II é do 004/2008#7 (contrato 014/2008).')
# 001/2004
cadeia('T0081', '001/2004', '1', '001/2005', extra='O aviso (S29) descreve o LOTE A como "LT Cuiabá - Itumbiara - 500 kV", exatamente o objeto do contrato; o S03 detalha os trechos Cuiabá - Ribeirãozinho - Intermediária - Itumbiara.')
cadeia('T0084', '001/2004', '2', '002/2005')
cadeia('T0086', '001/2004', '4', '003/2005')
cadeia('T0087', '001/2004', '5', '004/2005')
cadeia('T0088', '001/2004', '6', '005/2005', extra='Mesmo vínculo já registrado pelo lado do contrato em T0048.')
cadeia('T0089', '001/2004', '7', '006/2005')
cadeia('T0090', '001/2004', '8', '007/2005')
cadeia('T0091', '001/2004', '9', '008/2005', extra='O aviso e o contrato falam em C2; o S03 diz "C1". Único lote/contrato Milagres - Coremas no período.')
cadeia('T0082', '001/2004', '10', '009/2005')
cadeia('T0083', '001/2004', '11', '010/2005')
# 004/2008
cadeia('T0218', '004/2008', '1', '008/2008')
cadeia('T0222', '004/2008', '3', '010/2008', extra='A SE chamada "Itacoatiara" no lote aparece como "Itacoara" no contrato; Oriximiná e Cariri (Manaus) coincidem.')
cadeia('T0223', '004/2008', '4', '011/2008', extra='Mesmo vínculo já registrado pelo lado do contrato em T0031/T0034 (SE Maggi = Brasnorte).')
cadeia('T0224', '004/2008', '5', '012/2008')
cadeia('T0225', '004/2008', '6', '013/2008')
cadeia('T0226', '004/2008', '7', '014/2008', extra='Circuito C1. O C2 é do 001/2009#12 (contrato 018/2009).')
cadeia('T0227', '004/2008', '8', '015/2008')
cadeia('T0228', '004/2008', '9', '016/2008')
cadeia('T0219', '004/2008', '10', '017/2008')
cadeia('T0220', '004/2008', '11', '018/2008', extra='O contrato descreve só "SE Atibaia II"; é o único contrato com essa SE.')
cadeia('T0221', '004/2008', '12', '019/2008')


# ---------------- lote sem contrato próprio, objeto relicitado ----------------
def relicitado(t, leilao, lote, novos, extra, ressalva):
    _, rr = RES[(leilao, lote)]
    chave = f'{rr["NumLeilao"]}#{lote}'
    fav, venc = aviso_fonte(leilao, lote)
    fontes = [fav, ('S03', *rs(leilao, lote))]
    partes = []
    for lei2, lote2, contrato in novos:
        _, r2 = RES[(lei2, lote2)]
        fontes += [('S03', *rs(lei2, lote2)), ('S01', *xl(contrato)), ('S02', *sg(contrato))]
        partes.append(f'{r2["NumLeilao"]}#{lote2} ({r2["DatLeilao"]}, {r2["NomVencedorLeilao"].strip()}) -> contrato {contrato} ({SIG[contrato][1]["DscRazaoSocial"]}, {SIG[contrato][1]["DatAsnCcd"]})')
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'{chave} ({rr["DatLeilao"]}) foi adjudicado a {venc}, mas nenhum contrato da listagem ANEEL tem o objeto do lote assinado após o leilão. '
                   f'O mesmo objeto voltou a leilão: {"; ".join(partes)}. {extra}').strip(),
        decisao=f'Manter {chave} sem contrato: o lote não gerou contrato próprio e o objeto foi licitado de novo. Não ligar ao contrato do leilão posterior.',
        porque='O resultado oficial (S03) registra o mesmo objeto em leilão posterior, que gerou contrato com outro titular; o vencedor de um lote relicitado não assina contrato desse objeto.',
        valor='Sem contrato (objeto relicitado)', unidade='', periodo=rr['DatLeilao'],
        fontes=fontes,
        descartadas='Descartado ligar o lote ao contrato do leilão posterior (vencedor, data e lote diferentes).',
        limites=('O ato de desistência/caducidade da adjudicação não foi localizado nem lido. ' + ressalva).strip(),
        autoconf='Objeto do lote e do leilão posterior conferidos em S03; contratos posteriores em S01/S02; adjudicação original no aviso.',
        proximo='Se necessário, localizar no portal de leilões o ato que revogou a adjudicação do lote original.')


relicitado('T0085', '001/2004', '3', [('005/2006', '7', '013/2007')],
           extra='O lote de 2006 acrescenta a SE Foz do Iguaçu Norte 230/138 kV.', ressalva='')
relicitado('T0102', '001/2009', '2', [('001/2010', '3', '012/2010'), ('001/2010', '2', '011/2010')],
           extra='A LT Monte Claro - Garibaldi voltou como 001/2010#3 e a SE Caxias6 dentro do 001/2010#2.',
           ressalva=('Os trechos LT Porto Alegre 8 - Porto Alegre 9 e LT Nova Santa Rita - Porto Alegre 9 não foram localizados em leilão ou contrato posterior. '
                     'O vencedor do 001/2010 foi a RS Energia e o titular no SIGET é AXIA Sul (ex-Eletrosul); a relação entre as duas não foi verificada.'))


# ---------------- lotes fantasmas 005/2015#B3:xx = 001/2024#N ----------------
LOTE_2024_TAREFA = {}
for r in ler('tarefas.csv')[1]:
    m = re.match(r'vw_lotes_sem_vinculo:001/2024#(\d+)$', r['id_origem'])
    if m: LOTE_2024_TAREFA[int(m.group(1))] = r['numero_tarefa']


def fantasma(t, b3, lote, contrato):
    with open(f'dados/{t}.json', encoding='utf-8') as fh:
        f = json.load(fh)['recortes_exatos']['marts.fct_lote_leilao'][0]
    assert f['lote'] == f'B3:{b3}', (t, f['lote'])
    n03, rr = RES[('001/2024', str(lote))]
    teto = float(rr['VlrRAPEditalLeilao'].replace('.', '').replace(',', '.'))
    assert abs(teto - float(f['rap_teto_brl'])) < 0.01 and abs(rap('001/2024', str(lote)) - float(f['rap_vencedora_brl'])) < 0.01, t
    venc, cnpj = AVISO_2024[lote]
    _, sr = SIG[contrato]
    fontes = [('XML', f['b3_localizador'] + f', entrada NomLoteLeilao="Lote {lote}"',
               f'DscXmlLeilao: CODIGOLEILAO="1/2024" DATAHORALEILAO="2024-03-28 10:00:00"; lote {b3}; RAP teto {f["rap_teto_brl"]}; RAP vencedora {f["rap_vencedora_brl"]}; vencedor {f["vencedor_declarado"]}'),
              ('S03', *rs('001/2024', str(lote))),
              ('S34', f'tabela de adjudicação, lote {lote}', f'{lote}: {venc} - CNPJ {cnpj}'),
              ('S01', *xl(contrato)), ('S02', *sg(contrato))]
    extra = ''
    if lote == 4:
        fontes.append(('S06', 'Leilão 1/2024-ANEEL; DescricaoEmpreendimento, LOTE 4',
                       'LOTE 4 (RN, PB, PE, AL): LT 500 kV Ceará Mirim II - João Pessoa II C1; LT 500 kV João Pessoa II - Pau Ferro C1; LT 500 kV Garanhuns II - Messias C1; trechos de LT 230 kV na SE Pilões III'))
        extra = ('No S03 o NomEmpreendimento do lote 4 repete o texto do lote 3 (Morada Nova - Pacatuba); a descrição oficial do edital (S06) mostra que o lote 4 é '
                 'Ceará Mirim II - João Pessoa II - Pau Ferro, objeto do contrato 007/2024. ')
    real = LOTE_2024_TAREFA.get(lote)
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'"005/2015#B3:{b3}" não é um lote do Leilão 5/2015. No XML de sessões, o registro IdeLeilao 41 (rotulado 05/2015) traz também as entradas "Lote 1" a "Lote 15", '
                   f'cujo próprio XML diz CODIGOLEILAO="1/2024" e data 28/03/2024. A RAP teto e a vencedora do B3:{b3} são idênticas às de 001/2024#{lote} no resultado oficial (linha {n03}). '
                   f'O aviso de homologação do 1/2024 adjudica o lote {lote} a {venc} (CNPJ {cnpj}). {extra}'
                   f'O contrato do lote é {contrato} ({sr["DscRazaoSocial"]}, CNPJ {sr["NumCNPJ"]}, assinado em {sr["DatAsnCcd"]}).'
                   + (f' O lote real é tratado em {real}.' if real else '')),
        decisao=f'Corrigir a chave: 005/2015#B3:{b3} = 001/2024#{lote} (lote duplicado sob o leilão errado). O lote 001/2024#{lote} liga ao contrato {contrato}.',
        porque='Código do leilão e data no próprio XML, RAPs idênticas ao resultado oficial do 1/2024 e objeto do contrato igual ao do lote. Mesmo tipo de erro de chave B3 x ANEEL visto em T0194.',
        valor=f'001/2024#{lote}; contrato {contrato}', unidade='lote de leilão', periodo='2024-03-28',
        fontes=fontes,
        descartadas='Descartado tratar B3:xx como lote do 5/2015 (o 5/2015 teve 12 lotes, letras A a L, sessão de 18/11/2015).',
        limites='O erro está na montagem do pipeline a partir da API de sessões (registro 41 mistura dois leilões). ' + LIM_CONTRATO,
        autoconf=f'RAP teto e vencedora conferidas por igualdade exata (assert); CODIGOLEILAO lido no XML; CNPJ no aviso S34; contrato em S01/S02.',
        proximo='Avisar o coordenador: o pipeline deve usar o CODIGOLEILAO de cada XML, e não o rótulo do registro da API, e remover os 14 lotes B3 duplicados do 5/2015.')


for t, b3, lote, contrato in [('T0278', '01', 1, '004/2024'), ('T0279', '02', 2, '005/2024'), ('T0280', '03', 3, '006/2024'), ('T0281', '04', 4, '007/2024'),
                              ('T0282', '05', 5, '008/2024'), ('T0283', '06', 6, '009/2024'), ('T0284', '08', 8, '011/2024'), ('T0285', '09', 9, '012/2024'),
                              ('T0286', '10', 10, '013/2024'), ('T0287', '11', 11, '014/2024'), ('T0288', '12', 12, '015/2024'), ('T0289', '13', 13, '016/2024'),
                              ('T0290', '14', 14, '017/2024'), ('T0291', '15', 15, '018/2024')]:
    fantasma(t, b3, lote, contrato)


# ---------------- completude ----------------
RI_LOC = 'blocos de texto por concessão (seção "Voltar") e tabela de concessões'
LIM_RI = 'Conclusão limitada ao que o RI publica na data da coleta; o RI pode passar a publicar o campo.'


def completude(t, status, resultado, decisao, porque, valor, fontes, limites, proximo, autoconf):
    TAREFAS[t] = dict(status=status, resultado=resultado, decisao=decisao, porque=porque, valor=valor, unidade='', periodo=HOJE,
                      fontes=fontes, descartadas='Não preencher com zero nem por inferência (por exemplo, a partir do tipo de concessão ou de outra concessão).',
                      limites=limites, autoconf=autoconf, proximo=proximo)


CINCO = 'Tangará (003/2023), Saíra (005/2023), Pitiguari (015/2022), Ananaí (001/2022) e Juruá (020/2024)'
for t, campo in [('T0057', 'aliquotas_pis_cofins'), ('T0061', 'rap_ri_inclui_pis_cofins'), ('T0062', 'regime_fiscal')]:
    completude(t, 'Concluída com evidência',
               (f'dim_concessao.{campo} vazio em 5/49: {CINCO}. No RI, os blocos de Tangará, Saíra, Pitiguari e Ananaí descrevem operação, extensão e prazo, '
                'mas não trazem regime fiscal nem alíquotas de PIS/COFINS; Juruá não tem bloco próprio (só a linha da tabela, como concessão em construção). '
                'As demais concessões trazem a frase "O seu regime fiscal é ... O PIS e COFINS relacionados são de ...".'),
               f'Manter dim_concessao.{campo} vazio nas 5 concessões: a fonte oficial não publica o dado.',
               'Lacuna da fonte, não da extração: o texto que alimenta o campo não existe para essas concessões.',
               'Vazio (fonte não publica)',
               [('S28', RI_LOC, 'Tangará/Saíra/Pitiguari/Ananaí: blocos sem "regime fiscal" e sem "PIS e COFINS"; Juruá: sem bloco ("Das concessões acima citadas, 1 está em construção, Juruá")')],
               LIM_RI, 'Reverificar no RI quando as concessões novas ganharem nota fiscal.',
               'Busca pelos termos "regime fiscal" e "PIS e COFINS" em cada bloco do S28.')

completude('T0058', 'Concluída com evidência',
           ('dim_concessao.contabilizacao vazio em 17/49 (PATESA, Munirah, ATE, ATE II, ATE III, TSN, ETEO, GTESA, NTE, STE, Novatrans, Miracema, Sant\'Ana, '
            'Tangará, Saíra, Pitiguari e Juruá). O RI só usa a frase "sua contabilização na TAESA é realizada via ..." para coligadas e controle compartilhado; '
            'os blocos dessas concessões próprias dizem "concessão própria" ou "incorporada à Holding", sem o campo, e Juruá não tem bloco.'),
           'Manter dim_concessao.contabilizacao vazio nas 17 concessões; não deduzir "consolidação integral" a partir de "concessão própria".',
           'O campo existe na fonte só para participações; para concessões próprias a fonte não o publica.',
           'Vazio (fonte não publica)',
           [('S28', RI_LOC, 'Frase "contabilização na TAESA é realizada via equivalência patrimonial" presente só nos blocos de coligadas/controle compartilhado (ex.: ETSE, ESDE, ESTE, Transirapé, Paraguaçu, Ivaí, EDTE)')],
           LIM_RI, 'Se o modelo precisar do campo, criar regra explícita e documentada para concessões próprias (decisão do coordenador).',
           'Busca pelo termo "contabiliza" nos 17 blocos do S28.')

completude('T0059', 'Concluída com evidência',
           'dim_concessao.extensao_km vazio em 3/49: ESDE (025/2009), ETSE (006/2012) e São Gotardo (024/2012). Na tabela do RI a coluna Km traz "-" para as três, e os blocos citam só subestações.',
           'Manter dim_concessao.extensao_km vazio: as três concessões não têm linha de transmissão.',
           'A fonte publica "-" (sem extensão), não um número omitido; não preencher com zero sem regra do modelo.',
           'Vazio (concessões só de subestação)',
           [('S28', 'tabela de concessões, coluna Km*', 'ESDE | 3 | 2009 | Não | 49,98% | - | 1; ETSE | 3 | 2012 | Não | 19,09% | - | 2; SÃO GOTARDO | 3 | 2012 | Não | 100,00% | - | 1')],
           LIM_RI, 'Nenhum.', 'Linhas da tabela conferidas no S28.')

completude('T0060', 'Concluída com evidência',
           ('dim_concessao.inicio_operacao_texto vazio em 7/49. Seis são lacunas da fonte: Aimorés, Paraguaçu e Ivaí (blocos sem data de operação), Sant\'Ana (bloco sem data), '
            'ESTE (bloco diz "se encontra em fase de construção" e "previsão ... fevereiro de 2022", texto desatualizado sem data efetiva) e Juruá (sem bloco, em construção). '
            'Uma é falha de extração: o bloco do Transirapé diz "Transirapé entrou em operação maio de 2007" (sem a preposição "em" antes do mês).'),
           'Preencher Transirapé (012/2005) com "maio de 2007"; manter vazio nas outras seis.',
           'O RI publica a data do Transirapé; nas outras seis a fonte não publica data de entrada em operação.',
           'Transirapé: "maio de 2007"; demais: vazio',
           [('S28', 'bloco "Transirapé (Companhia Transirapé de Transmissão)"', 'Transirapé entrou em operação maio de 2007. A operação se encontra no Estado de Minas Gerais, com aproximadamente 61 km de 230kV'),
            ('S28', 'blocos de Aimorés, Sant\'Ana, ESTE, Paraguaçu e Ivaí; tabela (Juruá)', 'sem "entrou em operação"/"iniciou operação"; ESTE: "se encontra em fase de construção ... previsão é que a ESTE inicie suas operações fevereiro de 2022"')],
           LIM_RI + ' O texto da ESTE está desatualizado no próprio RI.',
           'Ajustar no pipeline a expressão que lê a data de operação para aceitar "entrou em operação <mês> de <ano>".',
           'Busca por "entrou em opera" e "iniciou opera" nos 7 blocos.')

NUM_S01 = f'arquivo inteiro ({len(XL_TODAS)} linhas)'
completude('T0063', 'Concluída com evidência',
           'dim_contrato_transmissao.concessionaria_lista_aneel vazio em 1/413: contrato 032/2018 (IdeCcd 6444). O número não aparece em nenhuma linha da listagem ANEEL (S01). '
           'No SIGET, a linha 69 tem o contrato sem agente, CNPJ e razão social, com assinatura em 04/06/1996 e término em 03/06/2026.',
           'Manter vazio: o contrato 032/2018 não está na listagem oficial.', 'Lacuna das duas fontes oficiais, não da extração.', 'Vazio (contrato fora da listagem ANEEL)',
           [('S01', NUM_S01, 'nenhuma linha com Nº do contrato = 032/2018'), ('S02', *sg('032/2018'))],
           'Não foi possível identificar a concessão de origem do registro 032/2018 com as fontes salvas.',
           'Perguntar à ANEEL/SIGET a que concessão corresponde o IdeCcd 6444, se o registro precisar ser mantido.', 'Busca por 032/2018 em S01 e S02.')
completude('T0065', 'Concluída com evidência',
           'dim_contrato_transmissao.empreendimento vazio em 1/413: contrato 032/2018, ausente da listagem ANEEL (S01), que é a fonte do campo. Ver T0063.',
           'Manter vazio: o contrato 032/2018 não está na listagem oficial.', 'Mesmo registro e mesma causa de T0063.', 'Vazio (contrato fora da listagem ANEEL)',
           [('S01', NUM_S01, 'nenhuma linha com Nº do contrato = 032/2018'), ('S02', *sg('032/2018'))],
           'Ver T0063.', 'Ver T0063.', 'Busca por 032/2018 em S01 e S02.')
for t, campo in [('T0068', 'titular_id_agente_aneel'), ('T0069', 'titular_sigla_aneel')]:
    completude(t, 'Concluída com evidência',
               f'dim_contrato_transmissao.{campo} vazio em 1/413: contrato 032/2018. A linha 69 do SIGET traz IdAgente, NumCNPJ e DscRazaoSocial vazios.',
               'Manter vazio: o SIGET não associa agente ao contrato 032/2018.', 'Lacuna da fonte oficial. Ver T0063.', 'Vazio (SIGET sem agente)',
               [('S02', *sg('032/2018'))], 'Ver T0063.', 'Ver T0063.', 'Linha 69 do S02 conferida.')
n26 = [v for n, v in XL_TODAS if v and v[0] == '010/2026'][0]
completude('T0070', 'Concluída com evidência',
           f'dim_contrato_transmissao.ufs vazio em 2/413: 032/2018 (fora da listagem ANEEL, ver T0063) e 010/2026 (LOBO-GUARÁ), cuja linha na listagem ANEEL tem a coluna UF vazia.',
           'Manter vazio nos dois contratos: a listagem oficial não informa UF.', 'Lacuna da fonte oficial.', 'Vazio (listagem sem UF)',
           [('S01', 'FirstSheet!A26:F26 (010/2026)', f'{n26[0]} | {n26[1]} | UF="{n26[3]}" | vigente até {n26[4]}'), ('S01', NUM_S01, 'nenhuma linha com Nº do contrato = 032/2018')],
           'Não se deduziu a UF a partir do nome das instalações.', 'Reverificar a listagem ANEEL em nova coleta.', 'Linha 26 do S01 conferida.')
for t, campo in [('T0066', 'rap_ciclo'), ('T0067', 'rap_siget_mm')]:
    completude(t, 'Concluída com evidência',
               (f'dim_contrato_transmissao.{campo} vazio em 2/413: 020/2008 (EVRECY) e 032/2018. No SIGET, o 020/2008 termina em 17/07/2025 e o 032/2018 em 03/06/2026, '
                'ambos antes do ciclo 2027-2028 usado no campo; por isso não há módulos de RAP desses contratos na prévia do ciclo. '
                'Observação: o contrato 010/2026 (LOBO-GUARÁ), assinado em 03/06/2026, cita "Continuidade da prestação de serviço" da LT Santa Cabeça - Nilo Peçanha; '
                'pode ser o sucessor do 032/2018, mas isso não foi comprovado.'),
               'Manter vazio: contratos encerrados não têm RAP no ciclo 2027-2028.',
               'A data de término no SIGET é anterior ao ciclo; a ausência de RAP é esperada, não erro de extração.',
               'Vazio (contrato encerrado antes do ciclo)',
               [('S02', *sg('020/2008')), ('S02', *sg('032/2018')), ('S02', *sg('010/2026'))],
               'A prévia de RAP do SIGET não está salva nesta pasta; a conclusão usa a data de término do contrato. A sucessão 032/2018 -> 010/2026 é só indício.',
               'Se o modelo precisar de RAP histórica desses contratos, usar a REH do ciclo em que estavam vigentes.',
               'Datas de término conferidas nas linhas 69 e 70 do S02.')
completude('T0064', 'Não comprovado',
           'dim_contrato_transmissao.declaracao_polimero vazio em 32/413 (ex.: 006/2011 SLTE, 011/2007 ATE VI, 010/2008 MANAUS TR). O campo vem da base Polímero, que não é fonte desta pasta.',
           'Não preencher: a verificação depende da base Polímero/composição societária, fora do escopo Dev2.',
           'Sem fonte oficial salva que publique a declaração; o critério de entrega não permite depender do trabalho de outro dev.',
           'Não comprovado', [],
           'Não houve consulta à base Polímero nem ao quadro de sócios da Receita.',
           'Responsável pela base Polímero: conferir se os 32 titulares têm declaração mais recente; se não, registrar como lacuna da fonte.',
           'Recorte dados/T0064.json lido; nenhuma fonte oficial disponível para o campo.')
completude('T0071', 'Não comprovado',
           'fct_documento_contratual.contratos_no_texto vazio em 241/1426 PDFs: o número do contrato não é legível nas 3 primeiras páginas (PDF digitalizado). É limite da extração de texto, não da fonte.',
           'Não preencher manualmente: aguardar OCR dos 241 PDFs.',
           'Preencher sem OCR exigiria leitura manual de 241 documentos; os PDFs estão no acervo de outro agente (Agentes/Dados Coletados/Contratos_ANEEL).',
           'Não comprovado', [],
           'PDFs não reprocessados nesta rodada.',
           'Rodar o OCR indicado no recorte ("imercado ocr contratos --escopo todos") e reavaliar.',
           'Recorte dados/T0071.json lido.')


# ---------------- alertas RI x SIGET ----------------
def alerta(t, contrato, linha_ri, campo, ri, siget, explicacao):
    _, sr = SIG[contrato]
    TAREFAS[t] = dict(
        status='Informativo',
        resultado=f'{contrato} ({sr["DscRazaoSocial"]}): {campo} no RI = {ri}; no SIGET = {siget}. {explicacao}',
        decisao='Manter Informativo. Não alterar a base: o SIGET (ANEEL) segue como referência do contrato; a diferença vem da forma de divulgação do RI.',
        porque=explicacao,
        valor='Informativo', unidade='', periodo=HOJE,
        fontes=[('S28', 'tabela de concessões', linha_ri), ('S02', *sg(contrato))],
        descartadas='Não propor correção sem documento do contrato ou aditivo.',
        limites='Termos aditivos e atos de prorrogação não foram lidos (portal de contratos em HTTP 403 nas rodadas anteriores).',
        autoconf='Linha da tabela do RI (S28) e linha do SIGET (S02) conferidas.',
        proximo='Nenhum.')


alerta('T0362', '003/2017', 'PARAGUAÇU | 3 | 2017 | Não | 50,00% | 338 | 2 | 93,68 | fev/47', 'Término', 'fev/47', '28/06/2047',
       'O RI informa só mês/ano e bate com 30 anos contados da assinatura (10/02/2017 -> fev/2047). O SIGET registra término 4 meses depois, provavelmente por prorrogação posterior, não verificada.')
alerta('T0365', '004/2017', 'AIMORÉS | 3 | 2017 | Não | 50,00% | 208 | 2 | 62,77 | fev/47', 'Término', 'fev/47', '06/04/2047',
       'O RI informa só mês/ano e bate com 30 anos contados da assinatura (10/02/2017 -> fev/2047). O SIGET registra término 2 meses depois, provavelmente por prorrogação posterior, não verificada.')
alerta('T0366', '020/2024', 'JURUÁ | 3 | 2024 | Não | 100,00% | 0 | 1 | 20,53 | mar/54', 'Término', 'mar/54', '09/12/2054',
       'O SIGET dá exatamente 30 anos da assinatura (09/12/2024 -> 09/12/2054). O "mar/54" do RI não corresponde à assinatura nem ao leilão (2/2024, 27/09/2024); provável erro de divulgação do RI.')
alerta('T0364', '004/2019', 'CAJUÍ | 3 | 2018 | Não | 100,00% | 734 | 4 | 103,85 | mar/49', 'Assinatura', '2018', '22/03/2019',
       'O "2018" do RI é o ano do leilão de origem (004/2018#4, 20/12/2018, vencedor Energisa S.A.), não o da assinatura. O término do RI (mar/49) bate com 30 anos da assinatura do SIGET.')
TAREFAS['T0364']['fontes'].append(('S03', *rs('004/2018', '4')))
alerta('T0363', '015/2016', 'EDTE | 3 | 2016 | Não | 49,99% | 164 | 3 | 59,90 | dez/46; notas: "** Ponderado pela participação, incluindo reforços e Rede de Fronteira"', 'RAP (R$ milhões)', '74,9 (valor do recorte; a tabela atual mostra 59,90 no ciclo 26/27)', '54,39 (valor do recorte)',
       ('As bases não são comparáveis diretamente: o RI informa a RAP ponderada pela participação da TAESA (49,99%), incluindo reforços e Rede de Fronteira, e o valor muda a cada ciclo '
        '(74,9 no recorte; 59,90 na tabela atual do ciclo 26/27); o SIGET informa a RAP do contrato. Com as fontes salvas não foi possível reconciliar os números: '
        'a ponderação reduziria o valor do RI, que ainda assim fica acima do SIGET. Não há prova de erro em nenhuma das fontes.'))
TAREFAS['T0363']['limites'] += ' O arquivo de RAP do SIGET usado no recorte não está salvo nesta pasta; o valor 54,39 vem do recorte dados/T0363.json.'

assert len(TAREFAS) == 80, len(TAREFAS)


# ---------------- registro ----------------
ct, tarefas = ler('tarefas.csv')
ce, evid = ler('evidencias.csv')
cd, decs = ler('decisoes.csv')
cb, buscas = ler('buscas.csv')


def prox(lista, campo, prefixo):
    ns = [int(m.group(1)) for x in lista if (m := re.match(re.escape(prefixo) + r'(\d+)$', x[campo]))]
    return max(ns, default=0) + 1


idx = {r['numero_tarefa']: r for r in tarefas}
feitas = 0
for t, s in sorted(TAREFAS.items()):
    if any(d['numero_tarefa'] == t and RODADA in d['autoconferencia'] for d in decs):
        continue
    r = idx[t]
    ant = [d for d in decs if d['numero_tarefa'] == t]
    ids_e, arqs, hashes, locs, urls = [], [], [], [], []
    n = prox(evid, 'evidencia_id', f'Dev2-{t}-E')
    for k, loc, trecho in s['fontes']:
        arq, fonte, url, coleta, lim = FONTES[k]
        eid = f'Dev2-{t}-E{n:02d}'; n += 1
        evid.append(dict(evidencia_id=eid, numero_tarefa=t, fonte_oficial=fonte, url_documento=url, data_coleta=coleta,
                         periodo_referencia=s['periodo'], arquivo_relativo=arq, sha256=HASH[k], pagina_linha_coluna_no=loc,
                         trecho_relevante=trecho, o_que_comprova=s['decisao'], limitacoes=lim, executor=EXEC))
        ids_e.append(eid); arqs.append(arq); hashes.append(f'{eid[-3:]}={HASH[k]}'); locs.append(f'{eid[-3:]}: {loc}'); urls.append(url)
    b = prox(buscas, 'busca_id', f'Dev2-{t}-B')
    buscas.append(dict(busca_id=f'Dev2-{t}-B{b:02d}', numero_tarefa=t, executor=EXEC, data_hora_fuso=AGORA,
                       url_oficial=' | '.join(dict.fromkeys(urls)) or 'https://leilao.aneel.gov.br',
                       termos_pesquisados=r['pesquisar_por'] + ' | objeto/empreendimento, aviso de homologação, campo na fonte oficial',
                       resultado=s['resultado'][:400],
                       erro_ou_impedimento=('Avisos baixados sem bloqueio em 2026-11-28 (portal leilao.aneel.gov.br). Portal de contratos/CEDOC não usado (HTTP 403 nas rodadas anteriores; não contornado).'
                                            if urls else s['limites']),
                       proxima_tentativa=s['proximo']))
    dn = prox(decs, 'decisao_id', f'Dev2-{t}-D')
    did = f'Dev2-{t}-D{dn:02d}'
    decs.append(dict(decisao_id=did, numero_tarefa=t, id_origem=r['id_origem'], data_hora_fuso=AGORA, executor=EXEC, situacao=s['status'],
                     valor_anterior=(ant[-1]['valor_proposto'] if ant else r['valor_a'] or r['objeto_exato']), valor_proposto=s['valor'],
                     unidade=s['unidade'], periodo_referencia=s['periodo'], decisao=s['decisao'], por_que=s['porque'],
                     ids_evidencias=','.join(ids_e), alternativas_descartadas=s['descartadas'], limitacoes=s['limites'],
                     autoconferencia=f"{s['autoconf']} ({RODADA})", substitui_decisao_id=(ant[-1]['decisao_id'] if ant else '')))
    r.update(status_equipe=s['status'], executor_nome=EXEC, data_inicio=r['data_inicio'] or HOJE,
             resultado_verificado=s['resultado'], decisao_tomada=s['decisao'], por_que_decidiu=s['porque'], valor_proposto=s['valor'],
             evidencia_url=' | '.join(dict.fromkeys(urls)), evidencia_arquivo='; '.join(dict.fromkeys(arqs)), evidencia_sha256='; '.join(hashes),
             evidencia_localizador='; '.join(locs), periodo_referencia=s['periodo'], data_coleta=AGORA,
             impedimento_proximo_passo=s['proximo'] if s['proximo'] != 'Nenhum.' else 'Nenhum impedimento.',
             data_conclusao=AGORA if s['status'] in ('Concluída com evidência', 'Informativo') else '',
             ids_evidencias=','.join(x for x in [r['ids_evidencias']] + ids_e if x),
             ids_decisoes=','.join(x for x in [r['ids_decisoes'], did] if x), autoconferencia=s['autoconf'])
    feitas += 1

gravar('tarefas.csv', ct, tarefas); gravar('evidencias.csv', ce, evid); gravar('decisoes.csv', cd, decs); gravar('buscas.csv', cb, buscas)

cm, man = ler('manifesto_entrega.csv')
mi = {m['arquivo']: m for m in man}
alvos = ['buscas.csv', 'decisoes.csv', 'evidencias.csv', 'tarefas.csv'] + [v[0] for k, v in FONTES.items() if k != 'XML'] + ['scripts/registrar_etapa3_20261128.py']
for a in alvos:
    h = sha(a)
    if a in mi: mi[a]['sha256'] = h
    else: man.append(dict(arquivo=a, sha256=h))
gravar('manifesto_entrega.csv', cm, man)
print(f'tarefas registradas nesta execução: {feitas}; agora em {AGORA}')
