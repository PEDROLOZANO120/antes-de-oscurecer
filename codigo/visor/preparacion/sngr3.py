# Baja los reportes nacionales de monitoreo (dos por dia) y los informes de las dos provincias; guarda solo el texto
import json,re,requests,os,sys,time,concurrent.futures as cf,site
sys.path.append(site.getusersitepackages()); import pymupdf
L=json.load(open('datos/sngr_todo.json')); D='../visor_sngr/txt/'; os.makedirs(D,exist_ok=True)
P=[(d,u) for d,u in L if re.search(r'Monitoreo[_-]Nacional|(SitRep|Informe)[^/]*(Esmeraldas|Manab)',u,re.I) and 'Infograf' not in u]
def b(a):
    d,u=a; f=D+u.split('/')[-1][:-4]+'.txt'
    if os.path.exists(f): return 1
    for k in range(3):
        try:
            r=requests.get(u,timeout=60)
            if r.content[:5]!=b'%PDF-': return 0
            with pymupdf.open(stream=r.content,filetype='pdf') as p: t='\f'.join(q.get_text() for q in p)
            open(f,'w',encoding='utf8').write(d+'\n'+t); return 1
        except Exception as e: time.sleep(2)
    return 0
t0=time.time(); n=ok=0; print(len(P),flush=True)
with cf.ThreadPoolExecutor(5) as x:
    for z in x.map(b,P[::-1]):
        n+=1; ok+=z
        if n%40==0: print(n,ok,'%.0f s'%(time.time()-t0),flush=True)
print('fin',n,ok,'%.0f s'%(time.time()-t0))
