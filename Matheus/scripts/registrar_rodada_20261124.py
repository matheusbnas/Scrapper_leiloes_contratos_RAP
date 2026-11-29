"""Rodada 2026-11-24 (Dev2): contratos sem lote, leilões recentes e controle mudou.

Registra buscas, evidências, decisões e atualiza tarefas.csv/manifesto_entrega.csv.
Fontes: arquivos oficiais salvos em evidencias/_compartilhado (S01..S13) e o XML de
sessões já salvo em evidencias/T0001/E002_ANEEL_sessoes_leiloes.json.

Uso (na pasta Matheus):  python -I -X utf8 scripts/registrar_rodada_20261124.py
Idempotente: não duplica linhas se já houver decisão desta rodada para a tarefa.
"""
import csv, hashlib, json, os, re, zipfile, xml.etree.ElementTree as ET
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
AGORA = datetime.now().astimezone().isoformat(timespec='seconds')
HOJE = AGORA[:10]
EXEC = 'Matheus Bernardes (Dev2), com apoio do Claude Code'
RODADA = 'rodada 2026-11-24'
C = 'evidencias/_compartilhado/'

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()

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
            'Cópia da planilha exportada da listagem ANEEL (mesmo arquivo/SHA de Jean/evidencias/fontes_20261116); inclui contratos até 022/2026.'),
    'S02': (C + 'S02_ANEEL_SIGET_contrato-agente_20261124.csv', 'ANEEL - Dados Abertos SIGET (Contrato Agente)',
            'https://dadosabertos.aneel.gov.br/dataset/beefe870-7452-4830-a7b0-6611e3d5eff6/resource/60e111c3-6ee1-412e-abe3-bc15af897537/download/siget-contrato-agente.csv', HOJE,
            'DatGeracaoConjuntoDados=2026-11-24; arquivo em latin-1.'),
    'S03': (C + 'S03_ANEEL_resultado-leiloes-transmissao_20261124.csv', 'ANEEL - Dados Abertos (resultado de leilões de transmissão)',
            'https://dadosabertos.aneel.gov.br/dataset/593537c6-9e0e-4ed9-817a-2c5d5de05147/resource/453cb742-8089-4c16-aaf2-42088b5553dc/download/resultado-leiloes-transmissao.csv', HOJE,
            'DatGeracaoConjuntoDados=2026-11-01; alguns NomEmpreendimento vêm truncados na origem.'),
    'S04': (C + 'S04_ANEEL_agentes-setor-eletrico_20261124.csv', 'ANEEL - Dados Abertos (agentes do setor elétrico)',
            'https://dadosabertos.aneel.gov.br/dataset/71d1007e-7e14-4875-8758-7e3a0d1118df/resource/64250fc9-4f7a-4d97-b0d4-3c090e005e1c/download/agentes-setor-eletrico.csv', HOJE,
            'Razão social atual; não traz histórico de nomes.'),
    'S05': (C + 'S05_ANEEL_API_editais_2026_20261124.json', 'ANEEL - API do portal de leilões (lista de editais 2026)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2026&TipoRamo=1', HOJE, 'Lista de documentos publicados por edital.'),
    'S06': (C + 'S06_ANEEL_API_editais_2024_20261124.json', 'ANEEL - API do portal de leilões (lista de editais 2024)',
            'https://leilao.aneel.gov.br/api/Edital/ListaEditais?AnoEdital=2024&TipoRamo=1', HOJE, 'Inclui DescricaoEmpreendimento do Leilão 2/2024 por lote/sublote.'),
    'S07': (C + 'S07_DOU_aviso_homologacao_leilao_1-2026_1a_etapa.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 1/2026 (1ª etapa)',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=8744', HOJE, 'DOU 14/05/2026, seção 3, p. 126.'),
    'S08': (C + 'S08_DOU_aviso_homologacao_leilao_1-2026_2a_etapa.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 1/2026 (2ª etapa)',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=8896', HOJE, 'DOU 13/08/2026, ed. 152, seção 3, p. 159.'),
    'S09': (C + 'S09_ANEEL_resultado_leilao_1-2026_2a_etapa.pdf', 'ANEEL - Resultados da 2ª sessão do Leilão 1/2026',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=8786', HOJE, 'Quadro-resumo; extração de texto desalinha colunas.'),
    'S10': (C + 'S10_DOU_aviso_homologacao_leilao_1-2020.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 1/2020',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=4481', HOJE, 'DOU 01/03/2021, ed. 39, seção 3, p. 118; PDF sem camada de texto, conferido visualmente.'),
    'S11': (C + 'S11_DOU_aviso_homologacao_leilao_2-2017.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 2/2017',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=5782', HOJE, 'DOU 22/02/2018, seção 3, p. 110; coluna CNPJ desalinhada na extração.'),
    'S12': (C + 'S12_DOU_aviso_homologacao_leilao_5-2016.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 5/2016',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=5885', HOJE, 'Página do DOU com outros atos; tabela do leilão no final.'),
    'S13': (C + 'S13_DOU_aviso_homologacao_leilao_13-2015_2a_etapa.pdf', 'ANEEL/DOU - Aviso de Homologação e Adjudicação 13/2015 (2ª etapa)',
            'https://leilao.aneel.gov.br/api/EditalDocumento/DownloadMidia?id=5980', HOJE, 'Publicado em 16/12/2016.'),
    'XML': ('evidencias/T0001/E002_ANEEL_sessoes_leiloes.json', 'ANEEL - API de sessões de leilões finalizados (XML B3)',
            'https://leilao.aneel.gov.br/api/LeilaoFinalizados/DadosLeilao', '2026-11-16', 'Arquivo já salvo na rodada anterior (T0001/E002).'),
}
for k, v in FONTES.items():
    assert os.path.exists(v[0]), v[0]
HASH = {k: sha(v[0]) for k, v in FONTES.items()}

# ---------------- localizadores ----------------
def linhas_xlsx(p):
    z = zipfile.ZipFile(p); ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    ss = [''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns)]
    out = {}
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).find('m:sheetData', ns).findall('m:row', ns):
        vals = []
        for c in r.findall('m:c', ns):
            v = c.find('m:v', ns); x = v.text if v is not None else ''
            if c.get('t') == 's': x = ss[int(x)]
            vals.append(x)
        if len(vals) > 2 and vals[2]:
            out.setdefault(vals[0], (int(r.get('r')), vals))
    return out

XL = linhas_xlsx(FONTES['S01'][0])
SIG = {}
with open(FONTES['S02'][0], encoding='latin1', newline='') as fh:
    for n, r in enumerate(csv.DictReader(fh, delimiter=';'), start=2):
        SIG[r['NumCnaCcd']] = (n, r)
RES = {}
with open(FONTES['S03'][0], encoding='latin1', newline='') as fh:
    for n, r in enumerate(csv.DictReader(fh, delimiter=';'), start=2):
        k = (re.sub(r'[^0-9/\-]', '', r['NumLeilao']).rstrip('-'), r['NumLoteLeilao'])
        RES[k] = (n, r)

def xl(c):
    n, v = XL[c]
    return f'FirstSheet!A{n}:F{n}', f"{v[0]} | {v[1]} | {v[2].replace('_x000D_', '').replace(chr(10), ' ')[:300]} | {v[3]} | vigente até {v[4]}"

def sg(c):
    n, r = SIG[c]
    return f'linha {n} (NumCnaCcd={c})', f"IdeCcd={r['IdeCcd']}; NumCnaCcd={c}; DatAsnCcd={r['DatAsnCcd']}; NumCNPJ={r['NumCNPJ']}; DscRazaoSocial={r['DscRazaoSocial']}"

def rs(leilao, lote):
    n, r = RES[(leilao, lote)]
    return f'linha {n} (NumLeilao={r["NumLeilao"]}; NumLoteLeilao={lote})', f"DatLeilao={r['DatLeilao']}; NomVencedorLeilao={r['NomVencedorLeilao']}; NomEmpreendimento={r['NomEmpreendimento'][:300]}"

# ---------------- especificação das tarefas ----------------
TAREFAS = {}

def contrato_lote(t, contrato, leilao, lote, extra='', ressalva='', fontes_extra=()):
    """Contrato sem lote confirmado: SIGET (contrato/data/titular) + listagem ANEEL (objeto) + resultado oficial (lote)."""
    _, rr = RES[(leilao, lote)]
    _, sr = SIG[contrato]
    chave = f'{rr["NumLeilao"]}#{lote}'
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'Contrato {contrato} (IdeCcd {sr["IdeCcd"]}, assinado em {sr["DatAsnCcd"]}, titular {sr["DscRazaoSocial"]}, CNPJ {sr["NumCNPJ"]}) '
                   f'tem como objeto, na listagem oficial ANEEL, "{XL[contrato][1][2].replace("_x000D_", "").replace(chr(10), " ")[:180]}". '
                   f'O resultado oficial ANEEL traz {chave} ({rr["DatLeilao"]}, vencedor {rr["NomVencedorLeilao"].strip()}) com o mesmo empreendimento: '
                   f'"{rr["NomEmpreendimento"][:180]}". {extra}').strip(),
        decisao=f'Identificar o contrato {contrato} como originado do lote {chave}.',
        porque=('Empreendimento do contrato (listagem oficial ANEEL) e do lote (resultado oficial ANEEL) coincidem; o leilão é anterior à assinatura; '
                'não há outro lote com o mesmo objeto antes da assinatura (busca em todo o dataset de resultados). Mesmo método já aceito em T0016/T0024/T0035. ' + ressalva).strip(),
        valor=chave, unidade='lote de leilão', periodo=rr['DatLeilao'],
        fontes=[('S01', *xl(contrato)), ('S02', *sg(contrato)), ('S03', *rs(leilao, lote))] + list(fontes_extra),
        descartadas='Não usar OCR isolado; não inferir por nome do vencedor/SPE ou grupo. Lotes com objeto parecido foram descartados por data posterior à assinatura, lote sem lance ou objeto diferente.',
        limites=('Cláusula do objeto do contrato assinado não inspecionada visualmente: portal de contratos/CEDOC continua em HTTP 403 (não contornado). '
                 'Vínculo sustentado por duas bases oficiais ANEEL independentes do PDF. ' + ressalva).strip(),
        autoconf=f'Contrato {contrato}, data de assinatura, titular e objeto conferidos em S01/S02; lote {chave}, data e empreendimento conferidos em S03.',
        proximo='Quando o portal de contratos voltar, conferir a cláusula primeira do contrato e registrar a página.',
    )

contrato_lote('T0011', '097/2000', '002/2000', '3')
contrato_lote('T0014', '087/2002', '002/2002', '8')
contrato_lote('T0015', '030/2017', '005/2016', '9',
              extra='O mesmo objeto foi licitado antes em 002/2013#5 (Consórcio MGF, 12/07/2013); como o contrato é de 11/08/2017, posterior ao leilão 005/2016 de 24/04/2017, a origem é 005/2016#9. O aviso de homologação do 5/2016 adjudica o lote 9 à RC Administração e Participações S.A. (CNPJ 03.932.129/0001-26).',
              ressalva='Objeto repetido em 002/2013#5; desempate pela data.',
              fontes_extra=[('S12', 'tabela do Leilão 5/2016, linha do lote 9', '9 RC Administração e Participações S.A. 03.932.129/0001-26')])
contrato_lote('T0017', '042/2001', '004/2000', '3')
contrato_lote('T0018', '007/2004', '001/2003', '5')
contrato_lote('T0019', '003/2004', '001/2003', '1')
contrato_lote('T0020', '085/2002', '002/2002', '6', extra='O objeto do contrato é o circuito C4 da Interligação Norte-Nordeste; o lote 002/2002#6 é o único com LT Margem Direita - Marabá 500 kV C4 (o C3 é do 004/2000#3, contrato 042/2001).')
for t in ('T0023', 'T0038', 'T0049'):
    contrato_lote(t, '003/2008', '004/2007', '3',
                  extra='A citação lida por OCR no pacote ("ANEXO 6C do Edital do Leilão nº 004/2007") aponta o mesmo lote (C = 3). Na listagem do contrato a SE é chamada "Brasnorte"; no lote, "Maggi".',
                  ressalva='Nome da SE Maggi/Brasnorte difere entre as fontes; LT Jauru-Juba CD, SE Juba e LT até Nova Mutum coincidem.')
contrato_lote('T0025', '040/2000', '007/1999', '1')
contrato_lote('T0026', '015/2013', '002/2013', '3',
              extra='A parte LT Rio Grande II - Barreiras I/II e SEs Barreiras/Rio Grande II coincide com 002/2013#3 (Consórcio Big Energy); o texto do lote no dataset vem truncado e não mostra a parte Gilbués II - Bom Jesus II - Eliseu Martins.',
              ressalva='Correspondência parcial por truncamento da fonte; nenhum outro lote anterior contém essas instalações.')
contrato_lote('T0027', '081/2002', '002/2002', '2')
contrato_lote('T0029', '012/2005', '002/2004', '2')
contrato_lote('T0030', '009/2004', '001/2003', '7')
for t in ('T0031', 'T0034'):
    contrato_lote(t, '011/2008', '004/2008', '4',
                  extra='A citação OCR do pacote ("ANEXO 6D do Edital do Leilão nº 004/2008") aponta o mesmo lote (D = 4). SE Maggi do lote corresponde à SE Brasnorte do contrato.')
contrato_lote('T0032', '006/2004', '001/2003', '4')
contrato_lote('T0036', '002/2002', '003/2001', '4')
contrato_lote('T0040', '043/2001', '004/2000', '2')
contrato_lote('T0041', '088/2000', '011/1999', '1')
contrato_lote('T0043', '095/2000', '002/2000', '1')
contrato_lote('T0044', '082/2002', '002/2002', '3')
contrato_lote('T0048', '005/2005', '001/2004', '6')
contrato_lote('T0050', '083/2002', '002/2002', '4', extra='003/2001#3 tem objeto parecido mas ficou SEM LANCE; descartado.')
contrato_lote('T0052', '008/2013', '001/2013', '1')
contrato_lote('T0053', '024/2012', '005/2012', '5', extra='Vencedor do lote: a própria TAESA.')
contrato_lote('T0055', '001/2002', '003/2001', '1',
              extra='A listagem do contrato chama a linha de "Goianinha - Mussuré C3"; o lote descreve "LT Goianinha - Mussuré 230 kV, C1, 51 km".',
              ressalva='Numeração do circuito difere (C3 no contrato, C1 no lote); único lote com esse par de SEs.')
contrato_lote('T0056', '011/2005', '002/2004', '1')

def lote_contrato(t, leilao, lote, contrato, extra='', fontes_extra=(), valor_ant_obs=''):
    _, rr = RES[(leilao, lote)]
    _, sr = SIG[contrato]
    chave = f'{rr["NumLeilao"]}#{lote}'
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'{chave} ({rr["DatLeilao"]}, vencedor {rr["NomVencedorLeilao"].strip()}): "{rr["NomEmpreendimento"][:160]}". '
                   f'Na listagem oficial ANEEL, o contrato {contrato} ({sr["DscRazaoSocial"]}, CNPJ {sr["NumCNPJ"]}, assinado em {sr["DatAsnCcd"]}) tem o mesmo objeto. {extra}').strip(),
        decisao=f'Ligar o lote {chave} ao contrato {contrato}.', porque='Objeto idêntico nas duas bases oficiais ANEEL e assinatura posterior ao leilão. ' + valor_ant_obs,
        valor=contrato, unidade='contrato de concessão', periodo=rr['DatLeilao'],
        fontes=[('S03', *rs(leilao, lote)), ('S01', *xl(contrato)), ('S02', *sg(contrato))] + list(fontes_extra),
        descartadas='Não ligar por nome do vencedor/SPE.',
        limites='Cláusula do contrato assinado não inspecionada (portal de contratos em HTTP 403, não contornado).',
        autoconf=f'Lote, data e objeto conferidos em S03; contrato, objeto, titular e assinatura em S01/S02.',
        proximo='Quando o portal voltar, conferir a cláusula primeira do contrato.')

lote_contrato('T0028', '002/2024', '3', '020/2024',
              extra='Na sessão B3 este lote é o código 04 ("LOTE 3", TAESA).',
              valor_ant_obs='Corrige a nota da manhã, que apontava o contrato 021/2024: pela listagem oficial, 021/2024 é da CT2/Cox (SE Barra II, lote 4).',
              fontes_extra=[('XML', '[3].LeilaoLotesFinalizados[3] (CODIGOLEILAO=2/2024; LOTEATUAL CODLOTE=04)', 'DESCLOTE=LOTE 3; VENCEDOR PROPONENTE=TAESA - TRANSMISSORA ALIANÇA DE ENERGIA ELÉTRICA S.A; VALORLANCE=17760000')])
lote_contrato('T0047', '005/2012', '5', '024/2012')
lote_contrato('T0358', '013/2015-2', '17', '015/2017',
              extra='Mesma conclusão de T0016/T0042. O outro candidato citado na ficha (030/2017, Lagoa Nova) é do lote 005/2016#9 (ver T0015). Aviso de homologação (S13): lote 17 adjudicado à TAESA, CNPJ 07.859.971/0001-30.',
              fontes_extra=[('S13', 'tabela, linha do lote 17', '17 Transmissora Aliança de Energia S.A - TAESA - CNPJ: 07.859.971/0001-30')])

# --- leilão 1/2026: contratos já assinados
for t, lote_aneel, lote_ed, contrato, aviso, desc in [
        ('T0146', '11', 'LOTE 8', '019/2026', 'S08', 'SE 230/138 kV Iguatemi 2 e trechos de LT 230 kV na LT Guaíra - Dourados C1 (MS)'),
        ('T0147', '12', 'LOTE 9', '020/2026', 'S08', 'SE 230/88 kV Dom Pedro I e trechos de LT 230 kV na LT São José dos Campos - Mogi das Cruzes (SP)'),
        ('T0148', '13', 'LOTE 10', '021/2026', 'S08', 'SE 500/138 kV Cuiabá Norte e trechos de LT 500 kV na LT Jauru - Cuiabá C2 (MT)'),
        ('T0149', '6', 'SUBLOTE 3C', '014/2026', 'S07', 'SE 500 kV Morada Nova - Compensações Síncronas (CE)')]:
    _, sr = SIG[contrato]
    venc = 'AXIA ENERGIA SUL S.A. (CNPJ 02.016.507/0001-69)' if aviso == 'S08' else 'ENGIE TRANSMISSÃO DE ENERGIA PARTICIPAÇÕES S.A. (CNPJ 36.207.020/0001-85)'
    etapa = '2ª etapa, homologada no DOU de 13/08/2026' if aviso == 'S08' else '1ª etapa, homologada no DOU de 14/05/2026'
    idx = {'11': 11, '12': 12, '13': 1, '6': 6}[lote_aneel]
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'001/2026, lote ANEEL {lote_aneel} = {lote_ed} do edital ({desc}); {etapa}, adjudicado a {venc}. '
                   f'O contrato já foi assinado: {contrato}, {sr["DscRazaoSocial"]} (CNPJ {sr["NumCNPJ"]}), DatAsnCcd {sr["DatAsnCcd"]}, '
                   f'com objeto idêntico ao do {lote_ed} na listagem oficial ANEEL.'),
        decisao=f'Ligar 001/2026#{lote_aneel} ao contrato {contrato}; a lacuna "contrato ainda não assinado" não procede mais.',
        porque='Objeto do contrato (S01) idêntico à descrição do lote no edital (S05); contrato assinado após a homologação; titular é SPE do vencedor adjudicado.',
        valor=contrato, unidade='contrato de concessão', periodo='2026-03-27',
        fontes=[(aviso, 'tabela de adjudicação', f'{lote_ed}: {venc}'),
                ('S05', 'Leilão 1/2026-ANEEL; DescricaoEmpreendimento', f'{lote_ed}: {desc}'),
                ('S01', *xl(contrato)), ('S02', *sg(contrato)),
                ('XML', f'[1].LeilaoLotesFinalizados[{idx}] (CODIGOLEILAO=1/2026)', f'DESCLOTE={lote_ed}; vencedor da sessão conferido')],
        descartadas='Não ligar só pelo nome da SPE (Naviraí/Vale do Paraíba/Jauru/Colibri): a ligação usa o objeto do contrato.',
        limites='Contrato assinado não inspecionado (portal de contratos em HTTP 403). SIGET ainda não lista as obras dos contratos 019 a 021/2026.' if aviso == 'S08' else 'Contrato assinado não inspecionado (portal de contratos em HTTP 403).',
        autoconf='Lote ANEEL x lote do edital conferido no XML da sessão; adjudicação no DOU; objeto e assinatura em S01/S02.',
        proximo='Nenhum para o vínculo; conferir a cláusula do contrato quando o portal voltar.')
# observação de data em 021/2026
TAREFAS['T0148']['limites'] += ' A listagem S01 informa "vigente até 09/08/2056" para 021/2026, enquanto o SIGET dá assinatura em 09/09/2026: provável erro de digitação na listagem; não altera o vínculo.'

# --- leilão 4/2026: contrato ainda não assinado (confirmado)
venc4 = {'1': ('01', 'LOTE 1', 'NEOENERGIA TRANSMISSÃO 3 SPE S.A'), '10': ('10', 'LOTE 8', 'CELEO REDES BRASIL S.A'), '2': ('02', 'LOTE 2', 'EDP TRANSMISSÃO GOIÁS S.A'),
         '3': ('03', 'LOTE 3', 'CYMI CONSTRUÇÕES E PARTICIPAÇÕES'), '4': ('04', 'LOTE 4', 'CELEO REDES BRASIL S.A'), '7': ('07', 'LOTE 5', 'CYMI CONSTRUÇÕES E PARTICIPAÇÕES'),
         '8': ('08', 'LOTE 6', 'COX BRASIL S.A'), '9': ('09', 'LOTE 7', 'NEOENERGIA TRANSMISSÃO 2 SPE S.A')}
for t, lote in [('T0248', '1'), ('T0249', '10'), ('T0250', '2'), ('T0251', '3'), ('T0252', '4'), ('T0253', '7'), ('T0254', '8'), ('T0255', '9')]:
    cod, ed, venc = venc4[lote]
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'004/2026 (30/10/2026), lote ANEEL {lote} = código B3 {cod} / {ed} do edital, vencedor {venc} (XML da sessão). '
                   'Em 2026-11-24 não há aviso de homologação publicado para o Leilão 4/2026 (último documento: resultados de 30/10/2026) '
                   'e o SIGET não lista nenhum contrato assinado depois de 022/2026 (10/09/2026).'),
        decisao='Manter o lote sem contrato: a situação é esperada (leilão recente, ainda sem homologação); não é erro de dado.',
        porque='Sem homologação e adjudicação não há assinatura de contrato; as duas fontes oficiais consultadas hoje confirmam a ausência.',
        valor='Sem contrato (aguardando homologação e assinatura)', unidade='', periodo='2026-10-30',
        fontes=[('XML', f'[0].LeilaoLotesFinalizados (CODIGOLEILAO=4/2026; CODLOTE={cod})', f'DESCLOTE={ed}; PROPONENTE={venc}'),
                ('S05', 'Leilão 4/2026-ANEEL; ListaEditalDocumento', 'último documento IdMidia 9043 "Resultados do Leilão nº 4/2026, realizado em 30/10/2026"; nenhum aviso de homologação'),
                ('S02', 'arquivo inteiro', 'maior NumCnaCcd de 2026 = 022/2026 (DatAsnCcd 10/09/2026); nenhum contrato posterior a 30/10/2026')],
        descartadas='Não presumir contrato nem titular a partir do vencedor.',
        limites='Ausência verificada em 2026-11-24; muda quando a ANEEL homologar e os contratos forem assinados.',
        autoconf='Chave lote ANEEL x código B3 conferida no XML (4A/4B deslocam a numeração do edital); data da consulta registrada.',
        proximo='Reverificar após o aviso de homologação do 4/2026 no portal de leilões e a assinatura dos contratos (SIGET).')

# --- controle mudou desde o leilão
def controle(t, leilao, lote, contrato, aviso, linha_aviso, cnpj_venc, extra=''):
    _, rr = RES[(leilao, lote)]
    _, sr = SIG[contrato]
    chave = f'{rr["NumLeilao"]}#{lote}'
    TAREFAS[t] = dict(
        status='Concluída com evidência',
        resultado=(f'{chave} ({rr["DatLeilao"]}): vencedor {rr["NomVencedorLeilao"].strip()}' + (f', CNPJ {cnpj_venc}' if cnpj_venc else '') +
                   f' (aviso de homologação). O lote está no contrato {contrato}, titular {sr["DscRazaoSocial"]} (CNPJ {sr["NumCNPJ"]}), assinado em {sr["DatAsnCcd"]}, '
                   f'com objeto idêntico ao do lote. {extra}').strip(),
        decisao='Confirmar vencedor e vínculo lote-contrato. A troca de controle é normal após venda da SPE; não há correção de dado.',
        porque='Vencedor confirmado no aviso de homologação; objeto do contrato coincide com o do lote; o titular é a SPE constituída para a concessão.',
        valor=f'vencedor confirmado; contrato {contrato}', unidade='', periodo=rr['DatLeilao'],
        fontes=[(aviso, linha_aviso[0], linha_aviso[1]), ('S03', *rs(leilao, lote)), ('S01', *xl(contrato)), ('S02', *sg(contrato))],
        descartadas='Grupo econômico atual não atribuído aqui (base Polímero / outro dev).',
        limites='Não verifica a cadeia societária da venda; só identidade do vencedor e vínculo com o contrato.',
        autoconf='Chave, data, vencedor (nome e CNPJ quando publicado), contrato e objeto conferidos.',
        proximo='Nenhum.')

eq = ('03.220.438/0001-73')
for t, lote, contrato in [('T0354', '12', '010/2017'), ('T0355', '14', '012/2017'), ('T0356', '15', '013/2017'), ('T0357', '16', '014/2017'),
                          ('T0359', '23', '020/2017'), ('T0360', '8', '007/2017'), ('T0361', '9', '008/2017')]:
    controle(t, '013/2015-2', lote, contrato, 'S13', ('tabela, linha do lote ' + lote, f'{lote} Equatorial Energia S.A. CNPJ: 03.220.438/0001-73'), eq,
             extra='O CNPJ candidato do pacote (03.220.438/0001-73) está correto.')
controle('T0294', '005/2016', '31', '048/2017', 'S12', ('tabela do Leilão 5/2016, linha do lote 31', '31 Equatorial Energia S.A. 03.220.438/0001-73'), eq,
         extra='O CNPJ candidato do pacote (03.220.438/0001-73) está correto.')
controle('T0174', '002/2017', '3', '003/2018', 'S11', ('tabela, linha do lote 3', '3 Sterlite Power Grid Ventures Limited'), '',
         extra='O pacote não traz CNPJ do vencedor; a coluna CNPJ do aviso está desalinhada na extração e não foi usada.')

# T0133: correção do CNPJ do vencedor
controle('T0133', '001/2020', '6', '004/2021', 'S10', ('tabela, linha do lote 6', '6 Companhia Estadual de Geração e Transmissão de Energia Elétrica - CEEE-GT 92.715.812/0001-31'), '92.715.812/0001-31')
TAREFAS['T0133'].update(
    resultado=TAREFAS['T0133']['resultado'] + (' O CNPJ candidato do pacote (02.016.507/0001-69) está ERRADO: no SIGET esse CNPJ é AXIA Sul (titular dos contratos históricos da '
               'Eletrosul, por exemplo 004/2004, 005/2006), não a CEEE-GT. O CNPJ 92.715.812/0001-31 é o mesmo que assinou o contrato 004/2021 e hoje se chama CPFL Transmissão.'),
    decisao='Corrigir a identidade do vencedor de 001/2020#6 para CNPJ 92.715.812/0001-31 (CEEE-GT). O titular do contrato é a mesma pessoa jurídica; a mudança de controle é posterior (privatização).',
    porque='O aviso de homologação no DOU publica o CNPJ do vencedor; o SIGET mostra o mesmo CNPJ no contrato 004/2021. O CNPJ 02.016.507/0001-69 não aparece no aviso.',
    valor='vencedor_cnpj=92715812000131', unidade='CNPJ',
    descartadas='Descartado 02.016.507/0001-69 (AXIA Sul), que não consta no aviso. Grupo econômico não atribuído aqui.',
    autoconf='CNPJ lido no PDF do DOU (imagem conferida visualmente) e no SIGET; nomes atuais no cadastro de agentes (S04).')
TAREFAS['T0133']['fontes'].append(('S04', 'NumCnpj=92715812000131 e NumCnpj=02016507000169',
                                   '92715812000131 = CPFL TRANSMISSAO S.A. (CPFL Transmissão); 02016507000169 = AXIA ENERGIA SUL S.A. (AXIA Sul)'))
TAREFAS['T0133']['fontes'].append(('S02', 'linhas NumCnaCcd 004/2004, 005/2006, 055/2001, 080/2002',
                                   '004/2004 e 005/2006: CNPJ 2016507000169 (AXIA Sul); 055/2001 e 080/2002: CNPJ 92715812000131 (CPFL Transmissão)'))

# T0194: vínculo errado (código B3 03 confundido com lote ANEEL 3)
TAREFAS['T0194'] = dict(
    status='Concluída com evidência',
    resultado=('Na sessão B3 do 2/2024, o código 03 é o "SUBLOTE 1B" (Consórcio Engie Brasil Transmissão) e o código 04 é o "LOTE 3" (TAESA). '
               'O pacote ligou 002/2024#B3:03 ao contrato 020/2024 (JURUÁ), mas 020/2024 tem o objeto do LOTE 3 (SE 440/138 kV Estância), vencido diretamente pela TAESA. '
               'O Sublote 1B (LT 525 kV Abdon Batista 2 - Segredo C1 e LT 525 kV Cascavel Oeste - Segredo C1) faz parte do Lote 1, adjudicado inteiro à Engie (RAP R$ 252.245.000), '
               'e está no objeto do contrato 019/2024 (GRAÚNA TRANSMISSORA DE ENERGIA S.A.).'),
    decisao='Corrigir: 002/2024#B3:03 (Sublote 1B) pertence ao contrato 019/2024 (Graúna), não ao 020/2024 (Juruá). A "mudança de controle Engie para TAESA" é falso positivo.',
    porque='Descrição dos sublotes no edital (S06) e objeto dos contratos na listagem ANEEL (S01): Segredo/Cascavel Oeste estão em 019/2024; Estância está em 020/2024. O XML da sessão mostra a numeração B3.',
    valor='contrato 019/2024', unidade='contrato de concessão', periodo='2024-09-27',
    fontes=[('XML', '[3].LeilaoLotesFinalizados[2] e [3] (CODIGOLEILAO=2/2024)', 'CODLOTE=03 DESCLOTE=SUBLOTE 1B, vencedor CONSÓRCIO ENGIE BRASIL TRANSMISSÃO; CODLOTE=04 DESCLOTE=LOTE 3, vencedor TAESA'),
            ('S06', 'Leilão 2/2024-ANEEL; DescricaoEmpreendimento', 'Sublote 1B: LT 525 kV Abdon Batista 2 - Segredo C1, CS; LT 525 kV Cascavel Oeste - Segredo C1. LOTE 3: SE 440/138 kV Estância.'),
            ('S03', *rs('002/2024', '1')), ('S01', *xl('019/2024')), ('S01', *xl('020/2024')), ('S02', *sg('019/2024'))],
    descartadas='Descartado 020/2024 (objeto do Lote 3). Não tratar o código B3 como número do lote ANEEL.',
    limites='Contrato assinado não inspecionado (portal de contratos em HTTP 403). A regra da B3 que combinou o Lote 1 com os sublotes não foi lida no edital; o resultado ANEEL só traz o Lote 1 inteiro.',
    autoconf='Numeração B3 x ANEEL conferida no XML; objeto dos contratos 019 e 020/2024 conferido na listagem; Juruá também confere com T0028.',
    proximo='Avisar o coordenador: revisar a chave B3 x ANEEL no 2/2024 (e onde houver sublotes) no pipeline.')

assert len(TAREFAS) == 55, len(TAREFAS)  # 31 contratos + 12 recentes + 11 controle + T0358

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
    # evidências
    ids_e, arqs, hashes, locs, urls = [], [], [], [], []
    n = prox(evid, 'evidencia_id', f'Dev2-{t}-E')
    for k, loc, trecho in s['fontes']:
        arq, fonte, url, coleta, lim = FONTES[k]
        eid = f'Dev2-{t}-E{n:02d}'; n += 1
        evid.append(dict(evidencia_id=eid, numero_tarefa=t, fonte_oficial=fonte, url_documento=url, data_coleta=coleta,
                         periodo_referencia=s['periodo'], arquivo_relativo=arq, sha256=HASH[k], pagina_linha_coluna_no=loc,
                         trecho_relevante=trecho, o_que_comprova=s['decisao'], limitacoes=lim, executor=EXEC))
        ids_e.append(eid); arqs.append(arq); hashes.append(f'{eid[-3:]}={HASH[k]}'); locs.append(f'{eid[-3:]}: {loc}'); urls.append(url)
    # busca
    b = prox(buscas, 'busca_id', f'Dev2-{t}-B')
    buscas.append(dict(busca_id=f'Dev2-{t}-B{b:02d}', numero_tarefa=t, executor=EXEC, data_hora_fuso=AGORA,
                       url_oficial=' | '.join(dict.fromkeys(urls)),
                       termos_pesquisados=r['pesquisar_por'] + ' | objeto/empreendimento do contrato e do lote',
                       resultado=s['resultado'][:400], erro_ou_impedimento='Portal de contratos (antigo.aneel.gov.br) e CEDOC seguem fora; não houve tentativa de contornar o bloqueio. DOU (in.gov.br) sem resposta.',
                       proxima_tentativa=s['proximo']))
    # decisão
    dn = prox(decs, 'decisao_id', f'Dev2-{t}-D')
    did = f'Dev2-{t}-D{dn:02d}'
    decs.append(dict(decisao_id=did, numero_tarefa=t, id_origem=r['id_origem'], data_hora_fuso=AGORA, executor=EXEC, situacao=s['status'],
                     valor_anterior=(ant[-1]['valor_proposto'] if ant else r['valor_a'] or r['objeto_exato']), valor_proposto=s['valor'],
                     unidade=s['unidade'], periodo_referencia=s['periodo'], decisao=s['decisao'], por_que=s['porque'],
                     ids_evidencias=','.join(ids_e), alternativas_descartadas=s['descartadas'], limitacoes=s['limites'],
                     autoconferencia=f"{s['autoconf']} ({RODADA})", substitui_decisao_id=(ant[-1]['decisao_id'] if ant else '')))
    # tarefa
    r.update(status_equipe=s['status'], executor_nome=EXEC, data_inicio=r['data_inicio'] or HOJE,
             resultado_verificado=s['resultado'], decisao_tomada=s['decisao'], por_que_decidiu=s['porque'], valor_proposto=s['valor'],
             evidencia_url=' | '.join(dict.fromkeys(urls)), evidencia_arquivo='; '.join(dict.fromkeys(arqs)), evidencia_sha256='; '.join(hashes),
             evidencia_localizador='; '.join(locs), periodo_referencia=s['periodo'], data_coleta=AGORA,
             impedimento_proximo_passo=s['proximo'] if s['proximo'] != 'Nenhum.' else 'Nenhum impedimento.',
             data_conclusao=AGORA if s['status'] == 'Concluída com evidência' else '',
             ids_evidencias=','.join(x for x in [r['ids_evidencias']] + ids_e if x),
             ids_decisoes=','.join(x for x in [r['ids_decisoes'], did] if x), autoconferencia=s['autoconf'])
    feitas += 1

gravar('tarefas.csv', ct, tarefas); gravar('evidencias.csv', ce, evid); gravar('decisoes.csv', cd, decs); gravar('buscas.csv', cb, buscas)

# manifesto
cm, man = ler('manifesto_entrega.csv')
mi = {m['arquivo']: m for m in man}
alvos = ['buscas.csv', 'decisoes.csv', 'evidencias.csv', 'tarefas.csv'] + [v[0] for k, v in FONTES.items() if k != 'XML'] + ['scripts/registrar_rodada_20261124.py']
for a in alvos:
    h = sha(a)
    if a in mi: mi[a]['sha256'] = h
    else: man.append(dict(arquivo=a, sha256=h))
gravar('manifesto_entrega.csv', cm, man)
print(f'tarefas registradas nesta execução: {feitas}; agora em {AGORA}')
