"""Segunda rodada: decisões revisadas individualmente, com fontes brutas independentes."""
from investigar_dev1 import BASE, REPO, BRONZE, readcsv, norm
from datetime import datetime, timezone, timedelta
import csv, json, hashlib, shutil
import openpyxl

NOW=datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec='seconds'); DATE=NOW[:10]
EXEC='Codex (assistente de IA; executor automatizado)'
F=BASE/'evidencias/fontes_20261116'
SIG=BRONZE/'sistema-de-gestao-da-transmissao-siget/siget-contrato-agente.csv'
XLS=REPO.parent/'Dados da Taesa/Contratos de Concessão/contratos-de-transmissao.xlsx'
for src in [SIG,XLS]:
    if not (F/src.name).exists(): shutil.copy2(src,F/src.name)
SIG=F/SIG.name; XLS=F/XLS.name
try: sig=readcsv(SIG)
except UnicodeDecodeError:
    with SIG.open(encoding='cp1252',newline='') as stream: sig=list(csv.DictReader(stream,delimiter=';'))
wb=openpyxl.load_workbook(XLS,read_only=True,data_only=True); sheet=wb.active
xl=[(i,list(r)) for i,r in enumerate(sheet.values,1) if i>1 and r[0] and r[2]]
ag=readcsv(next(F.glob('agentes-setor-eletrico__*.csv')))
tasks=readcsv(BASE/'tarefas.csv'); seedpath=REPO/'transformacao/seeds/ref_epe_concessionarias.csv'; seed=readcsv(seedpath,',')
approved={
 'T0389':('17553029000101','007/2013','Erro de digitação Trasnmissora; cadastro PARANAIBA TRANSMISSORA, contrato e LT 500 kV Barreiras II-Rio das Éguas concordantes.'),
 'T0429':('07114999000149','008/2007','ATE IV é rótulo histórico EPE. Cadastro/listagem identificam EVOLTZ IV; contrato contém Bateias-Curitiba 525 kV C2 e Canoinhas-São Mateus 230 kV C2, ambos presentes no recorte.'),
 'T0441':('21986001000127','006/2015','SE Morro Agudo do recorte corresponde à SE 500/138 kV do contrato. Razão oficial CPFL TRANSMISSAO DE ENERGIA MORRO AGUDO LTDA, não a CPFL Transmissão genérica.'),
 'T0448':('17079395000162','003/2013','SE Piracicaba do recorte corresponde à SE 440/138/13,8 kV do contrato. Razão oficial CPFL TRANSMISSAO DE ENERGIA PIRACICABA LTDA, não a CPFL Transmissão genérica.'),
 'T0455':('11638929000167','008/2010','Erro de grafia TRANSMISSO. MGE TRANSMISSAO no cadastro e SIGET; contrato descreve Mesquita-Viana 2 500 kV, Viana-Viana 2 345 kV e SE Viana 2. Não se cria vínculo individual de contrato para os trechos novos de Mutum.'),
 'T0456':('15286382000139','012/2012','Cadastro MATRINCHA TRANSMISSORA DE ENERGIA (TP NORTE). Contrato descreve Paranaíta-Cláudia-Paranatinga-Ribeirãozinho 500 kV e subestações. Identifica a empresa; não atribui contrato por aproximação a cada trecho.'),
 'T0460':('10242700000146','019/2008','Erro de grafia ENRGIA e forma societária desatualizada no rótulo. Cadastro e SIGET identificam COQUEIROS; contrato relaciona São Simão-Itaguaçu-Barra dos Coqueiros e respectivas subestações. Não corrigir tensão com base na descrição textual contraditória da listagem.'),
 'T0492':('27821748000101','036/2017','Rótulo EDP SP-MG corresponde às duas LT 500 kV Estreito-Cachoeira Paulista C1 e C2 do contrato, titular TRANSMISSORA SP-MG. Não usar CNPJ da holding EDP.'),
 'T0518':('27960581000160','052/2017','Razão EPE abreviada. Cadastro BRLIG IMPLANTACAO DE SISTEMAS DE TRANSMISSAO ELETRICA SOCIEDADE DE PROPOSITO ESPECIFICO LTDA; contrato Marituba-Utinga 230 kV C3 e C4 corresponde aos dois registros EPE.'),
 'T0522':('12285462000181','017/2010','Erro de grafia ENRGIA e forma societária desatualizada no rótulo. Cadastro/SIGET ENCRUZO NOVO e contrato LT Miranda-Encruzo Novo 230 kV mais SE Encruzo Novo corroboram identidade. Não se altera automaticamente o nome Miranda II no mapa.'),
 'T0551':('24253735000195','008/2016','Erro de grafia Firmonópolis. Cadastro FIRMINOPOLIS TRANSMISSAO e contrato LT Trindade-Firminópolis 230 kV corroboram o ativo EPE.'),
 'T0462':('89637490000145','','Razão KLABIN S.A. exata e único CNPJ no cadastro ANEEL. O filtro de comprimento da primeira rodada excluía nomes legais curtos; esta revisão verifica a razão inteira.'),
 'T0490':('35637424000146','','Razão OSLO I S/A exata e único CNPJ no cadastro ANEEL. Mantido numeral I, sem confundir com IV ou IX.')
}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows,sep=';'):
    with p.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=sep,quoting=csv.QUOTE_ALL);w.writeheader();w.writerows(rows)
def append(name,rows,idcol):
    p=BASE/(name+'.csv'); old=readcsv(p)
    with p.open(encoding='utf-8-sig',newline='') as stream: fields=next(csv.reader(stream,delimiter=';'))
    seen={r[idcol] for r in old}
    old.extend({k:r.get(k,'') for k in fields} for r in rows if r[idcol] not in seen)
    write(p,old)
backup=BASE/'evidencias/antes_rodada_02';backup.mkdir(exist_ok=True)
for p in [seedpath]+[BASE/(n+'.csv') for n in ['tarefas','decisoes','buscas','evidencias','identidades_comprovadas','classificacao_lacunas']]:
    if not (backup/p.name).exists():shutil.copy2(p,backup/p.name)
ev=[];dec=[];search=[];prop=readcsv(BASE/'identidades_comprovadas.csv')
for tid,(cnpj,contract,why) in approved.items():
    t=next(t for t in tasks if t['numero_tarefa']==tid)
    rows=[(i+2,r) for i,r in enumerate(ag) if r['NumCnpj']==cnpj]
    assert len(rows)==1 and rows[0][1]['IdcAtivo']=='A',tid
    if not contract:
        full=norm(t['objeto_exato'].partition(' - ')[2] or t['objeto_exato'])
        matches={r['NumCnpj'] for r in ag if norm(r['NomRazaoSocial'])==full}
        assert matches=={cnpj},(tid,matches)
    evidence=[]
    def evidence_add(suffix,path,url,period,loc,proof):
        eid=f'Dev1-{tid}-E-{suffix}';evidence.append(eid)
        ev.append(dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='ANEEL',url_documento=url,data_coleta=DATE,
          periodo_referencia=period,arquivo_relativo=path.relative_to(BASE).as_posix(),sha256=sha(path),pagina_linha_coluna_no=loc,
          trecho_relevante=proof,o_que_comprova='Identidade corroborada pela chave oficial e pelo ativo quando aplicável.',
          limitacoes='Fonte local oficial preservada; nome EPE pode ser histórico. Não atribui grupo nem RAP.',executor=EXEC))
    af=next(F.glob('agentes-setor-eletrico__*.csv'))
    evidence_add('A02',af,'https://dadosabertos.aneel.gov.br/dataset/agentes-do-setor-eletrico','2026-11-01',
      'linha '+str(rows[0][0]),rows[0][1]['NomRazaoSocial']+'; CNPJ '+cnpj)
    if contract:
        sr=[(i+2,r) for i,r in enumerate(sig) if r['NumCnaCcd']==contract]
        assert len(sr)==1 and sr[0][1]['NumCNPJ'].zfill(14)==cnpj,(tid,sr)
        xr=[(i,r) for i,r in xl if str(r[0]).strip()==contract]
        assert len(xr)==1,(tid,len(xr))
        evidence_add('S02',SIG,'https://dadosabertos.aneel.gov.br/dataset/sistema-de-gestao-da-transmissao-siget',
          sr[0][1]['DatGeracaoConjuntoDados'],'linha '+str(sr[0][0])+'; NumCnaCcd, NumCNPJ',contract+'; '+cnpj)
        evidence_add('L02',XLS,'https://antigo.aneel.gov.br/web/guest/contratos-de-transmissao',
          'Data de referência não declarada na planilha; cópia local conferida em '+DATE,
          sheet.title+'!A'+str(xr[0][0])+':F'+str(xr[0][0]),str(xr[0][1][2]))
    did=f'Dev1-{tid}-D-R02'
    oldid=t['ids_decisoes'].split(';')[-1]
    limitation='Identidade do nome EPE documentada. Banco/painel não reprocessados; não se presume grupo econômico nem transferência individual de ativo.'
    dec.append(dict(decisao_id=did,numero_tarefa=tid,id_origem=t['id_origem'],data_hora_fuso=NOW,executor=EXEC,
      situacao='Concluída com evidência',valor_anterior='',valor_proposto=cnpj,unidade='CNPJ',periodo_referencia='Ver evidências por fonte',
      decisao='Preencher a identidade no seed de concessionárias EPE.',por_que=why,ids_evidencias=';'.join(evidence),
      alternativas_descartadas='Candidatos por similaridade sem confirmação por chave e instalação; CNPJ de holding genérica.',
      limitacoes=limitation,autoconferencia='CNPJ único e ativo no cadastro; contrato/CNPJ no SIGET e instalação na listagem conferidos quando aplicável.',substitui_decisao_id=oldid))
    search.append(dict(busca_id=f'Dev1-{tid}-B-R02',numero_tarefa=tid,executor=EXEC,data_hora_fuso=NOW,
      url_oficial='https://dadosabertos.aneel.gov.br/dataset/sistema-de-gestao-da-transmissao-siget' if contract else ev[-1]['url_documento'],
      termos_pesquisados=t['objeto_exato']+'; '+contract+'; '+cnpj,resultado=why,erro_ou_impedimento='',proxima_tentativa=''))
    t.update(status_equipe='Concluída com evidência',resultado_verificado=why,decisao_tomada=dec[-1]['decisao'],por_que_decidiu=why,
      valor_proposto=cnpj,ids_decisoes=t['ids_decisoes']+';'+did,ids_evidencias=t['ids_evidencias']+';'+';'.join(evidence),
      impedimento_proximo_passo='',data_conclusao=DATE,autoconferencia=dec[-1]['autoconferencia'])
    for key,ek in [('evidencia_url','url_documento'),('evidencia_arquivo','arquivo_relativo'),('evidencia_sha256','sha256'),('evidencia_localizador','pagina_linha_coluna_no')]:t[key]=ev[-1][ek]
    if not any(p['numero_tarefa']==tid for p in prop):prop.append(dict(numero_tarefa=tid,concessionaria_epe=t['objeto_exato'],cnpj=cnpj,justificativa=why,ids_evidencias=';'.join(evidence),escopo=limitation))
    exists=[r for r in seed if r['concessionaria_epe']==t['objeto_exato']]
    if exists: assert len(exists)==1 and exists[0]['cnpj']==cnpj
    else: seed.append(dict(concessionaria_epe=t['objeto_exato'],cnpj=cnpj,justificativa=why+' Evidências '+ ';'.join(evidence)+' no pacote Dev1. '+limitation))
write(seedpath,seed,',');write(BASE/'tarefas.csv',tasks);write(BASE/'identidades_comprovadas.csv',prop)
append('decisoes',dec,'decisao_id');append('evidencias',ev,'evidencia_id');append('buscas',search,'busca_id')
print('Rodada 02: '+str(len(approved))+' identidades adicionais; total '+str(len(prop))+'. Banco não reprocessado.')
