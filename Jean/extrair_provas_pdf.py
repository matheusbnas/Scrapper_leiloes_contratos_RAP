from investigar_dev1 import BASE
from pypdf import PdfReader
import json
f=BASE/'evidencias/fontes_20261116'
docs=[('mme_867_2010.pdf','10.288.438'),('mme_87_2015.pdf','15.313.271'),('mme_395_2015.pdf','20.168.187'),('doe_rn_20250313.pdf','15.394.399'),('dou_20101213.pdf','11.637.090')]
out={}
for filename,term in docs:
    p=f/filename; reader=PdfReader(p); matches=[]
    for i,page in enumerate(reader.pages,1):
        text=page.extract_text() or ''
        if term in text:
            matches.append({'pagina_pdf':i,'texto':text})
            pos=text.find(term)
            print(filename,'página',i,text[max(0,pos-300):pos+1500],flush=True)
    assert matches,filename
    out[filename]=matches
    (f/(filename+'.texto.json')).write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
(f/'localizadores_geradoras.json').write_text(json.dumps({k:[r['pagina_pdf'] for r in v] for k,v in out.items()},indent=2),encoding='utf-8')
