from investigar_dev1 import BASE,REPO
import json,duckdb
c=duckdb.connect(str(REPO/'dados/armazem.duckdb'),read_only=True)
cands=json.loads((BASE/'candidatos_para_pesquisa.json').read_text(encoding='utf-8'))
inv={r['tarefa']:r for r in json.loads((BASE/'inventario_investigacao.json').read_text(encoding='utf-8'))}
out=[]
for cand in cands:
    tid=cand['tarefa']
    if not any(x in cand['objeto'].upper() for x in ['TRANSM','TRA -','TSLE','ETN','PARANA','CGT']): continue
    values=list({r['NumCnpj'] for r in cand['candidatos']})
    q=c.execute('select contrato,titular_cnpj,titular_sigla_aneel,concessionaria_lista_aneel,empreendimento,siget_linha from marts.dim_contrato_transmissao where titular_cnpj in (select unnest(?))',[values])
    rows=[dict(zip([d[0] for d in q.description],r)) for r in q.fetchall()]
    out.append(dict(tarefa=tid,objeto=cand['objeto'],ativos=inv[tid]['ativos'],contratos=rows))
    print(tid,cand['objeto'])
    print(' EPE:', '; '.join(dict.fromkeys(a.get('nome','') for a in inv[tid]['ativos'])))
    for r in rows: print(' SIGET:',r['contrato'],r['titular_cnpj'],r['titular_sigla_aneel'],r['empreendimento'])
(BASE/'candidatos_transmissao.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
