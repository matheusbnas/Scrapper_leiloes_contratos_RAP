from investigar_dev1 import BASE,REPO,readcsv
import duckdb,json,hashlib,csv
from collections import Counter

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=duckdb.connect(str(BASE/'validacao/armazem_validacao.duckdb'),read_only=True)
c.execute('attach ? as anterior (read_only)',[str(REPO/'dados/armazem.duckdb')])
prop=readcsv(BASE/'identidades_comprovadas.csv');approved={r['concessionaria_epe']:r['cnpj'] for r in prop}
stats={};changes=[]
for table,key in [('fct_linha_transmissao_geo','linha_id'),('fct_subestacao_geo','subestacao_id')]:
    sql=f'select {key}, concessionaria_epe,cnpj,geometria_wkt from {{prefix}}marts.{table}'
    old={r[0]:r for r in c.execute(sql.format(prefix='anterior.')).fetchall()}
    new={r[0]:r for r in c.execute(sql.format(prefix='')).fetchall()}
    assert old.keys()==new.keys(),('Chaves alteradas',table)
    for k,row in new.items():
        prev=old[k]
        assert row[1]==prev[1] and row[3]==prev[3],('Nome ou geometria alterados',k)
        if row[2]!=prev[2]:
            assert prev[2] is None and approved.get(row[1])==row[2],('Alteração inesperada',k,prev[2],row[2])
            changes.append(dict(tabela=table,chave=k,concessionaria_epe=row[1],valor_anterior='',cnpj=row[2]))
    stats[table]={'registros':len(new),'cnpj_nulo_antes':sum(r[2] is None for r in old.values()),'cnpj_nulo_depois':sum(r[2] is None for r in new.values())}
for obj,value in approved.items():
    r=c.execute('select cnpj from intermediate.int_epe__identidade_concessionaria where concessionaria_epe=?',[obj]).fetchall()
    assert r==[(value,)],(obj,r)
stats['fct_linha_contrato']={}
for col in ['cnpj_epe','contrato','grupo_titular','papel_controle']:
    if col=='papel_controle':continue
    stats['fct_linha_contrato'][col]={stage:c.execute(f'select count(*) from {prefix}marts.fct_linha_contrato where {col} is null').fetchone()[0] for stage,prefix in [('antes','anterior.'),('depois','')]}
original=REPO/'dados/armazem.duckdb'
stats.update(identidades_verificadas=len(approved),feicoes_preenchidas=len(changes),armazem_original_sha256=sha(original),geometrias_preservadas=True,identidades_anteriores_preservadas=True)
with (BASE/'validacao/alteracoes_geograficas.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(changes[0]),delimiter=';',quoting=csv.QUOTE_ALL);w.writeheader();w.writerows(changes)
(BASE/'validacao/comparacao_integracao.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
# Exporta todos os candidatos, sem escolher um contrato por CNPJ ou similaridade.
sql=(BASE/'validacao/target/compiled/imercado/models/intermediate/int_epe__linha_contrato.sql').read_text(encoding='utf-8')
sql=sql.split(',\nagreg as (')[0]+' select * from cand where linha_id in (select linha_id from marts.fct_linha_contrato where contrato is null) order by linha_id,contrato,ide_mdl'
q=c.execute(sql);rs=[dict(zip([d[0] for d in q.description],r)) for r in q.fetchall()]
(BASE/'validacao/candidatos_contratos_ambiguos.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
print('Contratos candidatos:',len(rs))
