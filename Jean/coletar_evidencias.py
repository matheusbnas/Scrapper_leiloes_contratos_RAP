from investigar_dev1 import BASE, BRONZE
from urllib.request import Request, urlopen
from datetime import datetime, timezone, timedelta
import hashlib, json, shutil

DEST=BASE/'evidencias'/'fontes_20261116'
DEST.mkdir(parents=True,exist_ok=True)
items=[
 ('T0373','mme_208_2018.pdf','https://www.gov.br/mme/pt-br/arquivos/portaria-spe-208-2018-de-24-09-2018-transmissao.pdf'),
 ('T0376','mme_98_2020.pdf','https://www.gov.br/mme/pt-br/assuntos/secretarias/secretaria-executiva/projetos-prioritarios-1/portarias-publicadas/2020/documentos/portaria-spe-098-2020-de-24-03-2020-transmcao.pdf/@@download/file'),
 ('T0369','doe_sc_20210122.pdf','https://portal.doe.sea.sc.gov.br/repositorio/2021/20210122/Jornal/2568.pdf'),
 ('T0370','aneel_voto_462_2025.pdf','https://www2.aneel.gov.br/cedoc/adsp2025462_1.pdf'),
 ('T0380','mme_867_2010.pdf','https://www.gov.br/mme/pt-br/arquivos/portaria-867-de-25-10-2010-publicado-no-dou-de-26-10-2010.pdf'),
 ('T0391','mme_87_2015.pdf','https://www.gov.br/mme/pt-br/arquivos/portaria-87-de-30-03-2015-publicado-no-dou-31-03-2015.pdf'),
 ('T0559','mme_395_2015.pdf','https://www.gov.br/mme/pt-br/arquivos/portaria-n-395-2015.pdf'),
 ('T0488','doe_rn_20250313.pdf','https://webdisk.diariooficial.rn.gov.br/Jornal/12025-03-13.pdf'),
 ('T0438','dou_20101213.pdf','https://www.gov.br/mme/pt-br/arquivos/do-13-12-2010-s1.pdf/@@download/file'),
]
logfile=DEST/'coleta.json'
log=json.loads(logfile.read_text(encoding='utf-8')) if logfile.exists() else []
for tid,name,url in items:
    if any(r['arquivo']==name for r in log): continue
    rec={'tarefa':tid,'arquivo':name,'url':url,'data_coleta':datetime.now(timezone(timedelta(hours=-3))).isoformat()}
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40) as response:
            blob=response.read(); rec['url_final']=response.url
        if not blob.startswith(b'%PDF'): raise ValueError('Resposta não é PDF; arquivo não utilizado como documento.')
        (DEST/name).write_bytes(blob)
        rec.update(sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob),resultado='PDF oficial salvo')
    except Exception as e: rec.update(resultado='Falha na coleta',erro=str(e))
    log.append(rec); logfile.write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
    print(tid,rec['resultado'],rec.get('erro',''),flush=True)
for pattern in ['agentes-setor-eletrico__*.csv','package_show__*.json']:
    p=sorted((BRONZE/'agentes-do-setor-eletrico/capturas').glob(pattern))[-1]
    target=DEST/p.name
    if not target.exists(): shutil.copy2(p,target)
print('Fontes preservadas em',DEST,flush=True)
