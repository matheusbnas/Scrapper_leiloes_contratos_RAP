from investigar_dev1 import BASE, REPO, readcsv
import duckdb, json

c=duckdb.connect(str(REPO/'dados/armazem.duckdb'),read_only=True)
def rows(sql,params=None):
    q=c.execute(sql,params or [])
    return [dict(zip([d[0] for d in q.description],r)) for r in q.fetchall()]

out={}
for task in readcsv(BASE/'tarefas.csv'):
    tid=task['numero_tarefa']; obj=task['objeto_exato']
    if obj.startswith('EPE_WEBMAP:'):
        doc=json.loads((BASE/'dados'/f'{tid}.json').read_text(encoding='utf-8-sig'))
        rr=[r for k,v in doc['recortes_exatos'].items() for r in v if 'contratos_possiveis' in r]
        poss=set(x.strip() for r in rr for x in (r.get('contratos_possiveis') or '').split(';') if x.strip())
        out[tid]={'registros':rr,'contratos':[z for x in sorted(poss) for z in rows('select * from marts.dim_contrato_transmissao where contrato=?',[x])]}
    elif not obj.startswith('fct_'):
        out[tid]={'identidade_atual':rows('select * from intermediate.int_epe__identidade_concessionaria where concessionaria_epe=?',[obj])}
(BASE/'cruzamento_armazem.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
for tid,d in out.items():
    if 'contratos' in d:
        print(tid, [(r.get('linha_epe'),r.get('cnpj_epe'),r.get('contratos_possiveis')) for r in d['registros']])
        for r in d['contratos']: print(' ',r['contrato'],r['titular_cnpj'],r['titular_sigla_aneel'],r['empreendimento'])
print('Leitura concluída; nenhuma alteração no armazém.')
