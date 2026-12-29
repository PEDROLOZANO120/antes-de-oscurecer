import requests,re,json,concurrent.futures as cf
S='https://www.gestionderiesgos.gob.ec/wp-json/wp/v2/media'
def q(p):
    for k in range(3):
        try:
            r=requests.get(S,params=p,timeout=50)
            if r.ok: return r.json()
            if r.status_code==400: return []
        except Exception: pass
    return []
P=[dict(search='Reporte_de_Monitoreo_Nacional',per_page=100,page=k,orderby='date',order='desc',after='2026-08-28T00:00:00',_fields='date,source_url') for k in range(1,5)]+[dict(search=s,per_page=100,page=k,orderby='date',order='desc',after='2026-08-28T00:00:00',_fields='date,source_url') for s in('Esmeraldas','Manabi') for k in(1,2,3)]
V={}
with cf.ThreadPoolExecutor(4) as x:
    for p,L in zip(P,x.map(q,P)):
        print(p['search'],p['page'],len(L),flush=True)
        for e in L: V[e['source_url']]=e['date']
L=sorted((d,u) for u,d in V.items() if u.lower().endswith('.pdf')); json.dump(L,open('datos/sngr_todo.json','w'))
M=[u.split('/')[-1] for d,u in L if 'Monitoreo_Nacional' in u or 'Monitoreo-Nacional' in u]; print(len(M),M[:3],M[-3:])
for t in('Esmeraldas','Manabi'): Z=[u.split('/')[-1] for d,u in L if t in u and re.search('SitRep|Informe',u)]; print(t,len(Z),Z[0],Z[-1])
