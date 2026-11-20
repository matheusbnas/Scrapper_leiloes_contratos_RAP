"""Investigação reproduzível do pacote Dev1; nunca infere identidade por similaridade."""
from pathlib import Path
import csv, json, re, unicodedata, hashlib, shutil

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[3]
BRONZE = REPO.parent / 'Dados Coletados' / 'Coleta_ONS_Aneel' / 'ANEEL' / 'ckan'

def readcsv(p, sep=';'):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=sep))

def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().upper()
    return re.sub('[^A-Z0-9]', '', s)

def names(s):
    # Preserva sufixo societário e numerais. Só acentos/pontuação/espaços são normalizados.
    return {norm(x) for x in [s, s.partition(' - ')[2], s.rpartition(' - ')[2]] if len(norm(x)) >= 10}

def inspect():
    agfile = sorted((BRONZE/'agentes-do-setor-eletrico/capturas').glob('agentes-setor-eletrico__*.csv'))[-1]
    agents = readcsv(agfile)
    tasks = readcsv(BASE/'tarefas.csv')
    findings=[]
    for task in tasks:
        tid=task['numero_tarefa']
        doc=json.loads((BASE/'dados'/f'{tid}.json').read_text(encoding='utf-8-sig'))
        rs=doc['recortes_exatos']
        candidates=[dict(r, linha=i+2) for i,r in enumerate(agents) if norm(r['NomRazaoSocial']) in names(task['objeto_exato'])]
        findings.append({'tarefa':tid,'objeto':task['objeto_exato'], 'tipo':task['o_que_verificar'].split(' — ')[0],
          'candidatos_exatos':candidates,'tabelas':{k:len(v) for k,v in rs.items()},
          'ativos':[{k:r.get(k) for k in ['linha_id','subestacao_id','nome','linha_epe','concessionaria_epe','contrato','contratos_possiveis','cnpj_epe','titular_cnpj','situacao_planejamento'] if k in r}
                    for v in rs.values() for r in v if isinstance(r,dict)][:15]})
    (BASE/'inventario_investigacao.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Fonte:',agfile,'Tarefas:',len(tasks))
    for f in findings:
        print(f['tarefa'],f['objeto'], 'EXATO='+','.join(c['NumCnpj'] for c in f['candidatos_exatos']), f['tabelas'])

if __name__=='__main__': inspect()
