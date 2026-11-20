from investigar_dev1 import BASE, BRONZE, readcsv, norm
import duckdb
import json

ag=readcsv(next((BRONZE/'agentes-do-setor-eletrico/capturas').glob('agentes-setor-eletrico__*.csv')))
index=[(norm(r['NomRazaoSocial']),dict(r,linha=i+2)) for i,r in enumerate(ag)]
db=duckdb.connect()
db.execute('create table candidatos(chave varchar, numero integer)')
db.executemany('insert into candidatos values (?,?)',[(k,i) for i,(k,r) in enumerate(index)])
out=[]
for t in readcsv(BASE/'tarefas.csv'):
    if t['status_equipe']!='Em pesquisa' or t['objeto_exato'].startswith(('fct_','EPE_WEBMAP:')): continue
    name=t['objeto_exato']; parts=[norm(s) for s in [name,name.partition(' - ')[2],name.rpartition(' - ')[2]] if s]
    # Apenas priorização humana. Nenhum resultado por similaridade é aprovado aqui.
    scores=db.execute('select numero, max(jaro_winkler_similarity(chave,p)) score from candidatos, unnest(?) u(p) group by numero order by score desc limit 3',[parts]).fetchall()
    ranked=[(score,index[i][1]) for i,score in scores]
    out.append({'tarefa':t['numero_tarefa'],'objeto':name,'candidatos':[dict(r,similaridade=round(score,3)) for score,r in ranked]})
    print(t['numero_tarefa'],name,flush=True)
    for score,r in ranked: print(' ',round(score,3),r['NumCnpj'],r['NomRazaoSocial'],'ativo='+r['IdcAtivo'],flush=True)
(BASE/'candidatos_para_pesquisa.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
