from investigar_dev1 import BASE, REPO, readcsv
from datetime import datetime,timezone,timedelta
from pypdf import PdfReader
import csv,json,hashlib,shutil
NOW=datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec='seconds');DATE=NOW[:10]
EXEC='Codex (assistente de IA; executor automatizado)';F=BASE/'evidencias/fontes_20261116'
tasks=readcsv(BASE/'tarefas.csv');sp=REPO/'transformacao/seeds/ref_epe_concessionarias.csv';seed=readcsv(sp,',')
prop=readcsv(BASE/'identidades_comprovadas.csv');ev=readcsv(BASE/'evidencias.csv');dec=readcsv(BASE/'decisoes.csv');search=readcsv(BASE/'buscas.csv')
coleta=json.loads((F/'coleta.json').read_text(encoding='utf-8'))
selected={
 'T0380':('10288438000170','mme_867_2010.pdf','2010-10-25',[1],
   'Portaria MME 867/2010 identifica a razão social completa e CNPJ. Art. 2 descreve o sistema de 230 kV até Mossoró II, a partir da geradora em Areia Branca/RN, coerente com os terminais e UF do recorte. Não igualar extensão de projeto e extensão geométrica.'),
 'T0488':('15394399000100','doe_rn_20250313.pdf','2025-03-13',[40],
   'Publicação oficial da renovação IDEMA 2024-212336/TEC/RLO-1291 identifica CNPJ e LT 230 kV Carcará II/Mossoró II, 52,1 km, em Areia Branca, Serra do Mel e Mossoró/RN. Mesmos terminais, tensão e região do recorte EPE.'),
 'T0559':('20168187000144','mme_395_2015.pdf','2015-08-19',[1,2],
   'Portaria MME 395/2015 identifica CENTRAIS EOLICAS UMBURANAS 1 S.A., CNPJ e CEG EOL.CV.BA.031738-1.01 em Sento Sé/BA. O cadastro ANEEL atual registra EOLICA UMBURANAS 1 S.A. com o mesmo CNPJ. Identifica a pessoa jurídica nomeada pela EPE, sem atribuir exclusividade da linha compartilhada.'),
 'T0398':('02016507000169','doe_sc_20210122.pdf','2021-01-22',[17],
   'DOE/SC 21442, página 17, identifica a COMPANHIA DE GERACAO E TRANSMISSAO DE ENERGIA ELETRICA DO SUL DO BRASIL (CGT Eletrosul) com CNPJ 02016507000169. É a razão social completa do rótulo EPE; coincide com os aliases CGT ELETROSUL já curados no seed. Não confundir com o CNPJ histórico da TSBE.')
}
backup=BASE/'evidencias/antes_rodada_03';backup.mkdir(exist_ok=True)
for p in [sp]+[BASE/(n+'.csv') for n in ['tarefas','evidencias','decisoes','buscas','identidades_comprovadas']]:
    if not (backup/p.name).exists():shutil.copy2(p,backup/p.name)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def add(rows,record,key):
    if any(r[key]==record[key] for r in rows):return
    rows.append({k:record.get(k,'') for k in rows[0]})
def write(p,rows,sep=';'):
    with p.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=sep,quoting=csv.QUOTE_ALL);w.writeheader();w.writerows(rows)
for tid,(cnpj,filename,period,pages,why) in selected.items():
    t=next(r for r in tasks if r['numero_tarefa']==tid);pdf=F/filename
    cap=next(r for r in coleta if r['arquivo']==filename and r.get('sha256'))
    assert sha(pdf)==cap['sha256']
    reader=PdfReader(pdf);text='\n'.join(reader.pages[p-1].extract_text() for p in pages)
    import re
    assert cnpj in re.sub(r'\D','',text),(tid,'CNPJ ausente nas páginas')
    eid=f'Dev1-{tid}-E-M03';did=f'Dev1-{tid}-D-R03'
    add(ev,dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='Diário Oficial / MME',url_documento=cap['url'],
      data_coleta=DATE,periodo_referencia=period,arquivo_relativo=pdf.relative_to(BASE).as_posix(),sha256=sha(pdf),
      pagina_linha_coluna_no='Página(s) PDF '+','.join(map(str,pages)),trecho_relevante=why,
      o_que_comprova='Identidade documentada da pessoa jurídica declarada pela EPE.',
      limitacoes='Não deduzir acionistas atuais de documentos históricos nem propriedade exclusiva de instalações compartilhadas.',executor=EXEC),'evidencia_id')
    add(dec,dict(decisao_id=did,numero_tarefa=tid,id_origem=t['id_origem'],data_hora_fuso=NOW,executor=EXEC,
      situacao='Concluída com evidência',valor_anterior='',valor_proposto=cnpj,unidade='CNPJ',periodo_referencia=period,
      decisao='Preencher CNPJ no seed da concessionária EPE.',por_que=why,ids_evidencias=eid,
      alternativas_descartadas='Similaridade sem documento; grupo econômico presumido.',limitacoes='Escopo de identidade da pessoa jurídica nomeada no mapa.',
      autoconferencia='CNPJ, razão social e localizador conferidos no PDF original; compatibilidade geográfica quando explicitada.',substitui_decisao_id=t['ids_decisoes'].split(';')[-1]),'decisao_id')
    if did not in t['ids_decisoes'].split(';'):t['ids_decisoes']+=';'+did
    if eid not in t['ids_evidencias'].split(';'):t['ids_evidencias']+=';'+eid
    t.update(status_equipe='Concluída com evidência',resultado_verificado=why,decisao_tomada='Preencher CNPJ no seed da concessionária EPE.',
      por_que_decidiu=why,valor_proposto=cnpj,impedimento_proximo_passo='',data_conclusao=DATE,evidencia_url=cap['url'],
      evidencia_arquivo=pdf.relative_to(BASE).as_posix(),evidencia_sha256=sha(pdf),evidencia_localizador='Página(s) PDF '+','.join(map(str,pages)),
      periodo_referencia=period,autoconferencia='CNPJ e identidade conferidos no documento original.')
    add(prop,dict(numero_tarefa=tid,concessionaria_epe=t['objeto_exato'],cnpj=cnpj,justificativa=why,ids_evidencias=eid,
      escopo='Identidade da pessoa jurídica declarada pela EPE; não atribui grupo ou propriedade exclusiva.'),'numero_tarefa')
    old=[r for r in seed if r['concessionaria_epe']==t['objeto_exato']]
    if old:assert old[0]['cnpj']==cnpj
    else:seed.append(dict(concessionaria_epe=t['objeto_exato'],cnpj=cnpj,justificativa=why+' Evidência '+eid+' no pacote Dev1.'))

# Identidade nominal encontrada, mas localização do empreendimento diverge: não aplicar candidato.
tid='T0391';t=next(r for r in tasks if r['numero_tarefa']==tid)
eid='Dev1-T0391-E-M03';did='Dev1-T0391-D-R03';pdf=F/'mme_87_2015.pdf';cap=next(r for r in coleta if r['arquivo']==pdf.name)
why='Portaria MME 87/2015 identifica Caiçara I (15313271000174) em Cruz/CE; a LT Carcará II-Amazonas da EPE está em Areia Branca/Serra do Mel/RN. Nome coincidente não comprova titularidade desta linha. Não aplicar a sugestão M2 anterior.'
add(ev,dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='MME',url_documento=cap['url'],data_coleta=DATE,periodo_referencia='2015-03-30',
 arquivo_relativo=pdf.relative_to(BASE).as_posix(),sha256=sha(pdf),pagina_linha_coluna_no='p. 1 art. 1; p. 2 anexo, Localização',
 trecho_relevante=why,o_que_comprova='CNPJ do empreendimento em CE, sem comprovar vínculo à LT do RN.',limitacoes='A empresa poderia deter outros ativos; divergência é impedimento de confirmação, não prova definitiva de erro EPE.',executor=EXEC),'evidencia_id')
add(dec,dict(decisao_id=did,numero_tarefa=tid,id_origem=t['id_origem'],data_hora_fuso=NOW,executor=EXEC,situacao='Não comprovado',
 valor_anterior='',valor_proposto='',periodo_referencia='EPE 2026 / Portaria 2015',decisao='Manter CNPJ nulo; rejeitar preenchimento por nome.',por_que=why,
 ids_evidencias=eid,alternativas_descartadas='15313271000174 por nome de usina sem vínculo ao ativo.',limitacoes='Identidade nominal conhecida; propriedade da LT não comprovada.',
 autoconferencia='Comparadas UFs e municípios no recorte e no anexo MME.',substitui_decisao_id=t['ids_decisoes'].split(';')[-1]),'decisao_id')
if did not in t['ids_decisoes']:t['ids_decisoes']+=';'+did
if eid not in t['ids_evidencias']:t['ids_evidencias']+=';'+eid
t.update(status_equipe='Não comprovado',resultado_verificado=why,decisao_tomada='Manter nulo por conflito de localização.',por_que_decidiu=why,
 impedimento_proximo_passo='Obter licença/outorga da LT 230 kV Carcará II-Amazonas, C1, Areia Branca/Serra do Mel/RN, com CNPJ do titular.',data_conclusao=DATE)
for cap in coleta:
    add(search,dict(busca_id='Dev1-'+cap['tarefa']+'-B-PDF-'+cap['arquivo'],numero_tarefa=cap['tarefa'],executor=EXEC,data_hora_fuso=cap['data_coleta'],
      url_oficial=cap['url'],termos_pesquisados=cap['arquivo'],resultado=cap['resultado'],erro_ou_impedimento=cap.get('erro',''),proxima_tentativa=''),'busca_id')
write(sp,seed,',')
for name,rows in [('tarefas',tasks),('evidencias',ev),('decisoes',dec),('buscas',search),('identidades_comprovadas',prop)]:write(BASE/(name+'.csv'),rows)
print('4 identidades adicionais; total',len(prop),'; Caiçara I mantida sem preenchimento por conflito geográfico.')
