# Lo que cuatro modelos anunciaban uno y dos dias antes para los 29 cantones, por hora, desde octubre
import requests,json,pandas as pd,numpy as np,time
C=json.load(open('../datos/cantones.json',encoding='utf8')); M=['ecmwf_ifs025','gfs_global','icon_global','ecmwf_aifs025_single']; P=[(c['c'],c['z'][0][2],c['z'][0][3]) for c in C]; F=[]; t=time.time()
for a,b in(('2026-10-01','2026-11-14'),('2026-11-15','2026-12-29')):
    for k in range(0,29,15):
        q=P[k:k+15]; r=requests.get('https://previous-runs-api.open-meteo.com/v1/forecast',params=dict(latitude=','.join(str(p[1]) for p in q),longitude=','.join(str(p[2]) for p in q),hourly='precipitation_previous_day1,precipitation_previous_day2',models=','.join(M),start_date=a,end_date=b,timezone='America/Guayaquil'),timeout=60)
        if r.status_code!=200: print(r.status_code,r.text[:200]); raise SystemExit
        for p,j in zip(q,r.json()):
            h=pd.DataFrame(j['hourly']); h['time']=pd.to_datetime(h.time); h['c']=p[0]; F.append(h)
        print(a,k,len(r.content),'%.0f s'%(time.time()-t),flush=True)
F=pd.concat(F); F.columns=[c.replace('precipitation_previous_day','d') for c in F.columns]; F.to_pickle('datos/prev29.pkl'); print(F.shape,list(F.columns)); print(F.isna().mean().round(3).to_dict()); print(F.groupby('c')[[c for c in F if c[0]=='d']].sum().round(0).head(5).to_string())
