"""Registra a rodada de investigação sem confundir proposta, seed e dados materializados.

Executar sem --aplicar gera apenas registros no pacote. --aplicar acrescenta ao seed
somente identidades comprovadas; não executa pipeline nem altera banco de dados.
"""
from investigar_dev1 import BASE, REPO, readcsv, norm
from datetime import datetime, timezone, timedelta
from collections import Counter
import csv, json, hashlib, shutil, sys

NOW=datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec='seconds')
DATE=NOW[:10]
EXECUTOR='Codex (assistente de IA; executor automatizado)'
FONTE=BASE/'evidencias/fontes_20261116'
AG=next(FONTE.glob('agentes-setor-eletrico__*.csv'))
META=json.loads(next(FONTE.glob('package_show__*.json')).read_text(encoding='utf-8'))
URL=next(r['url'] for r in META['result']['resources'] if r['format']=='CSV')
INVENTORY=json.loads((BASE/'inventario_investigacao.json').read_text(encoding='utf-8'))
CROSS=json.loads((BASE/'cruzamento_armazem.json').read_text(encoding='utf-8'))
COLETA=json.loads((FONTE/'coleta.json').read_text(encoding='utf-8'))
TASKS=readcsv(BASE/'tarefas.csv')
OLD={r['numero_tarefa']:dict(r) for r in TASKS}
SEED=REPO/'transformacao/seeds/ref_epe_concessionarias.csv'
seed=readcsv(SEED,',')
existing={r['concessionaria_epe']:r for r in seed}
backup=BASE/'evidencias/antes_rodada_01'
backup.mkdir(exist_ok=True)
for path in [SEED]+[BASE/f'{name}.csv' for name in ['tarefas','buscas','evidencias','decisoes']]:
    if not (backup/path.name).exists(): shutil.copy2(path,backup/path.name)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dumpcsv(path,rows,fields=None,sep=';'):
    fields=fields or list(rows[0])
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter=sep,quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(rows)
    tmp.replace(path)

def append_unique(name,records,key):
    path=BASE/f'{name}.csv'; rows=readcsv(path)
    with path.open(encoding='utf-8-sig',newline='') as f: fields=next(csv.reader(f,delimiter=';'))
    known={r[key] for r in rows}
    rows.extend({k:r.get(k,'') for k in fields} for r in records if r[key] not in known)
    dumpcsv(path,rows,fields)

def valid_cnpj(v):
    if not re_full(v): return False
    a=list(map(int,v))
    for end,weights in [(12,[5,4,3,2,9,8,7,6,5,4,3,2]),(13,[6,5,4,3,2,9,8,7,6,5,4,3,2])]:
        rest=sum(x*y for x,y in zip(a[:end],weights))%11
        if a[end] != (0 if rest<2 else 11-rest): return False
    return True
def re_full(v): return len(v)==14 and v.isdigit() and len(set(v))>1

ev=[]; buscas=[]; decisions=[]; propostas=[]; approved={}
special={
 'T0373':('27847973000117','mme_208_2018.pdf','2018-09-24','p. 1 art. 1; p. 2 anexo, itens 1, 2, 5 a 7',
          'Portaria MME 208/SPE: contrato 025/2017, lote 4 de 05/2016. Os seis pares de terminais e a SE Dourados 2 correspondem ao recorte EPE.'),
 'T0376':('27965298000120','mme_98_2020.pdf','2020-03-24','p. 1 art. 1; p. 2 anexo',
          'Portaria MME 98/SPE: contrato 041/2017, lote 23 de 05/2016, LT Campina Grande III-Pau Ferro, 500 kV, C1. Extensão de projeto 136 km versus geometria EPE 131,2 km não constitui igualdade de medidas.')
}
for f in INVENTORY:
    tid=f['tarefa']; t=next(t for t in TASKS if t['numero_tarefa']==tid)
    doc=BASE/'dados'/f'{tid}.json'; candidates=f['candidatos_exatos']
    conclusion=''; why=''; value=''; lim=''; nextstep=''; evidence_ids=[]; status='Em pesquisa'
    recid=f'Dev1-{tid}-E-R01'
    ev.append(dict(evidencia_id=recid,numero_tarefa=tid,fonte_oficial='Recorte do projeto (fonte secundária)',
      url_documento=t['url_a'],data_coleta=DATE,periodo_referencia='Fotografia do pacote de 2026-11-15',
      arquivo_relativo=doc.relative_to(BASE).as_posix(),sha256=sha(doc),pagina_linha_coluna_no='recortes_exatos',
      trecho_relevante=f['objeto'],o_que_comprova='Objeto, chaves e lacuna observada no pacote.',
      limitacoes='Não é evidência independente da identidade ou titularidade.',executor=EXECUTOR))
    evidence_ids.append(recid)
    if f['tipo']=='Concessionária do mapa sem CNPJ':
        searchid=f'Dev1-{tid}-B-R01'
        found=', '.join(f"{c['NumCnpj']} ({c['NomRazaoSocial']}, IdcAtivo={c['IdcAtivo']})" for c in candidates)
        buscas.append(dict(busca_id=searchid,numero_tarefa=tid,executor=EXECUTOR,data_hora_fuso=NOW,url_oficial=URL,
            termos_pesquisados=f['objeto'],resultado=found or 'Sem razão social exata e única no cadastro local ANEEL de 2026-11-01.',
            erro_ou_impedimento='Consulta a captura local; ausência não prova inexistência.',proxima_tentativa='Documento oficial do ativo, com CNPJ e histórico de titularidade.'))
        eid=f'Dev1-{tid}-E-A01'
        ev.append(dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='ANEEL - Agentes do Setor Elétrico',url_documento=URL,
          data_coleta='2026-11-16',periodo_referencia='2026-11-01',arquivo_relativo=AG.relative_to(BASE).as_posix(),sha256=sha(AG),
          pagina_linha_coluna_no='; '.join('linha '+str(c['linha']) for c in candidates) or 'Busca integral por razão social normalizada',
          trecho_relevante=found or 'Nenhuma correspondência exata.',o_que_comprova='Cadastro da pessoa jurídica declarada, quando único.',
          limitacoes='IdcAtivo é indicador ANEEL, não situação cadastral da Receita. Não comprova sozinho titularidade atual do ativo.',executor=EXECUTOR))
        evidence_ids.append(eid)
        cnpjs={c['NumCnpj'] for c in candidates}
        if len(cnpjs)==1 and all(c['IdcAtivo']=='A' for c in candidates) and tid!='T0369':
            value=next(iter(cnpjs)); status='Concluída com evidência'
            conclusion='Identificar o nome declarado pela EPE pelo CNPJ '+value+'.'
            why='Razão social completa exata após normalizar apenas acentos, pontuação e espaços; um único CNPJ no cadastro ANEEL. Sufixo societário e numerais preservados.'
            lim='Escopo: identidade da pessoa jurídica nomeada pela EPE, não prova independente de propriedade atual, contrato ou grupo econômico.'
        elif candidates:
            conclusion='Não aplicar associação automática.'
            why='Mais de um CNPJ exato.' if len(cnpjs)>1 else 'Cadastro indica agente inativo ou há evidência de incorporação; verificar sucessão antes de preencher a base atual.'
            nextstep='Conferir estabelecimento e ato de transferência/incorporação relativos aos ativos: '+ '; '.join(dict.fromkeys(a.get('nome','') for a in f['ativos']))
        else:
            conclusion='Manter CNPJ ausente até comprovar a identidade.'
            why='Não há correspondência exata no cadastro consultado. Sigla, aproximação de nome e grupo econômico não são identificadores suficientes.'
            nextstep='Pesquisar documento de outorga/licenciamento e cadastro pelo ativo: '+ '; '.join(dict.fromkeys(a.get('nome','') for a in f['ativos']))
        if tid in special:
            value,filename,period,locator,why=special[tid]
            capture=next(r for r in COLETA if r['arquivo']==filename and r.get('sha256'))
            pdf=FONTE/filename; assert sha(pdf)==capture['sha256']
            eid=f'Dev1-{tid}-E-M01'; evidence_ids.append(eid)
            ev.append(dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='Ministério de Minas e Energia',url_documento=capture['url'],
              data_coleta=DATE,periodo_referencia=period,arquivo_relativo=pdf.relative_to(BASE).as_posix(),sha256=sha(pdf),
              pagina_linha_coluna_no=locator,trecho_relevante=why,o_que_comprova='Identidade e vínculo documental com as instalações citadas pela EPE.',
              limitacoes='Documento histórico. Não atribuir automaticamente grupo, titular atual ou RAP.',executor=EXECUTOR))
            status='Concluída com evidência'; conclusion='Identificar a concessionária nomeada pela EPE pelo CNPJ '+value+'.'
            lim='Identidade documental histórica do nome EPE; não substitui titular atual de contrato. Não copiar acionistas históricos para grupo atual.'
            nextstep=''
        if tid=='T0495':
            why+=' Descartada a sugestão anterior 08824595000101 (ENERGETICA ALIANCA LTDA), pois é outra razão social.'
        if tid=='T0369':
            why+=' Documento DOE/SC de 22/01/2021 relata incorporação da TSBE pela CGT Eletrosul. Cadastro ANEEL ativo não elimina conflito temporal.'
            eid=f'Dev1-{tid}-E-S01'; evidence_ids.append(eid)
            capture=next(r for r in COLETA if r['arquivo']=='doe_sc_20210122.pdf' and r.get('sha256'))
            pdf=FONTE/capture['arquivo']
            ev.append(dict(evidencia_id=eid,numero_tarefa=tid,fonte_oficial='Diário Oficial de Santa Catarina',url_documento=capture['url'],data_coleta=DATE,
                periodo_referencia='2021-01-22',arquivo_relativo=pdf.relative_to(BASE).as_posix(),sha256=sha(pdf),pagina_linha_coluna_no='p. 17, protocolo de incorporação TSBE',
                trecho_relevante='TSBE 14820905000112 e incorporadora CGT Eletrosul 02016507000169.',o_que_comprova='Necessidade de distinguir identidade histórica e sucessora.',limitacoes='Verificar efetivação e titular atual no contrato.',executor=EXECUTOR))
    elif f['objeto'].startswith('EPE_WEBMAP:'):
        cross=CROSS[tid]
        conclusion='Preservar contrato nulo: vínculo continua ambíguo.'
        why='Candidatos do armazém: '+ '; '.join(f"{r['contrato']} / {r['titular_cnpj']} / {r['titular_sigla_aneel']}" for r in cross['contratos'])
        lim='CNPJ EPE coincidente não resolve sozinho o circuito; titular_cnpj do recorte pode vir de any_value entre candidatos.'
        nextstep='Conferir anexo técnico e circuito de '+f['objeto']+' nos contratos '+', '.join(r['contrato'] for r in cross['contratos'])+'.'
    else:
        conclusion='Decompor a lacuna por registro; manter em pesquisa os valores sem prova.'
        why='O preenchimento depende de identidade, vínculo de contrato ou lote de origem. Ausência não significa zero nem não aplicável.'
        nextstep='Consultar classificacao_lacunas.csv por tarefa e chave; resolver a dependência indicada.'
    if value:
        assert valid_cnpj(value),(tid,value)
        current=CROSS.get(tid,{}).get('identidade_atual',[])
        conflict=[r for r in current if r.get('cnpj') and r['cnpj']!=value]
        assert not conflict,(tid,conflict)
        if f['objeto'] in existing: assert existing[f['objeto']]['cnpj']==value
        approved[f['objeto']]=(value,tid)
        propostas.append(dict(numero_tarefa=tid,concessionaria_epe=f['objeto'],cnpj=value,justificativa=why,
          ids_evidencias=';'.join(evidence_ids),escopo=lim))
    decision_id=f'Dev1-{tid}-D-R01'
    decisions.append(dict(decisao_id=decision_id,numero_tarefa=tid,id_origem=t['id_origem'],data_hora_fuso=NOW,executor=EXECUTOR,
        situacao=status,valor_anterior='',valor_proposto=value,unidade='CNPJ' if value else '',periodo_referencia='Ver evidências por fonte',
        decisao=conclusion,por_que=why,ids_evidencias=';'.join(evidence_ids),alternativas_descartadas='Inferir por sigla, nome parecido ou preencher ausência com zero.',
        limitacoes=lim,autoconferencia='Chaves do recorte, unicidade e dígitos verificadores conferidos quando há proposta. Sem proposta: lacuna preservada.',substitui_decisao_id=''))
    t.update(status_equipe=status,executor_nome=EXECUTOR,data_inicio=t['data_inicio'] or DATE,resultado_verificado=why,
       decisao_tomada=conclusion,por_que_decidiu=why,valor_proposto=value,ids_evidencias=';'.join(evidence_ids),ids_decisoes=decision_id,
       impedimento_proximo_passo=nextstep,data_conclusao=DATE if value else '',autoconferencia=decisions[-1]['autoconferencia'],data_coleta=DATE,
       periodo_referencia='Ver evidências por fonte')
    main=next(e for e in ev if e['evidencia_id']==evidence_ids[-1])
    for target,key in [('evidencia_url','url_documento'),('evidencia_arquivo','arquivo_relativo'),('evidencia_sha256','sha256'),('evidencia_localizador','pagina_linha_coluna_no')]: t[target]=main.get(key,'')

for i,r in enumerate(COLETA,1):
    buscas.append(dict(busca_id=f"Dev1-{r['tarefa']}-B-W{i:02d}",numero_tarefa=r['tarefa'],executor=EXECUTOR,
      data_hora_fuso=r['data_coleta'],url_oficial=r['url'],termos_pesquisados=r['arquivo'],resultado=r['resultado'],
      erro_ou_impedimento=r.get('erro',''),proxima_tentativa='Consultar fonte alternativa oficial.' if r.get('erro') else ''))

lacunas=[]
for t in TASKS:
    if not t['objeto_exato'].startswith('fct_'): continue
    table,field=t['objeto_exato'].split('.',1)
    doc=json.loads((BASE/'dados'/f"{t['numero_tarefa']}.json").read_text(encoding='utf-8-sig'))
    for name,records in doc['recortes_exatos'].items():
        if table not in name: continue
        for r in records:
            if r.get(field) is not None: continue
            key=r.get('linha_id') or r.get('subestacao_id') or ''
            conc=r.get('concessionaria_epe') or ''
            proposal=approved.get(conc) if field=='cnpj' else None
            reason=('Sem identidade da concessionária' if field in ['cnpj','cnpj_epe'] else
                'Sem declaração de controle comprovada; não deduzir grupo' if field in ['papel_controle','grupo_titular'] else
                'Contrato ambíguo' if not r.get('contrato') else 'Lote de origem não comprovado documentalmente')
            lacunas.append(dict(numero_tarefa=t['numero_tarefa'],tabela=table,campo=field,chave=key,concessionaria_epe=conc,
                valor_anterior='',valor_proposto=proposal[0] if proposal else '',classificacao='dado encontrado' if proposal else 'não comprovado',
                fundamento='Identidade documentada na tarefa '+proposal[1] if proposal else reason,
                situacao_planejamento=r.get('situacao_planejamento',''),contrato=r.get('contrato') or '',
                contratos_possiveis=r.get('contratos_possiveis') or '',tarefa_evidencia=proposal[1] if proposal else '',
                aplicacao='Seed preparado; mart não reprocessado' if proposal else 'Nulo preservado'))

if '--aplicar' in sys.argv:
    for row in propostas:
        if row['concessionaria_epe'] not in existing:
            seed.append({k:row[k] for k in ['concessionaria_epe','cnpj','justificativa']})
            seed[-1]['justificativa']+=f" Evidências {row['ids_evidencias']} no pacote Dev1, coleta {DATE}. {row['escopo']}"
    dumpcsv(SEED,seed,list(seed[0]),sep=',')

append_unique('evidencias',ev,'evidencia_id')
append_unique('buscas',buscas,'busca_id')
append_unique('decisoes',decisions,'decisao_id')
dumpcsv(BASE/'tarefas.csv',TASKS)
dumpcsv(BASE/'identidades_comprovadas.csv',propostas)
dumpcsv(BASE/'classificacao_lacunas.csv',lacunas)
stats={'tarefas':len(TASKS),'status':dict(Counter(t['status_equipe'] for t in TASKS)),
       'identidades_documentadas':len(propostas),'seed_aplicado':'--aplicar' in sys.argv,'banco_reprocessado':False,
       'celulas_nulas_examinadas':len(lacunas),'celulas_com_proposta':sum(bool(r['valor_proposto']) for r in lacunas),
       'observacao':'As demais tarefas permanecem em pesquisa; não foram declaradas resolvidas.'}
(BASE/'resumo_rodada_01.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
