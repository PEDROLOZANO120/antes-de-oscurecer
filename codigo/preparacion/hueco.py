# ¿Sirve llenar con pronostico las 6 horas que el satelite todavia no trae a las 16:00?
import requests,pandas as pd,numpy as np,re
from rutas import AQUI
from rutas import LLUVIA as W
S=eval(re.search(r'^S=(\{.*\})$',open(AQUI+'pron_previo.py',encoding='utf8').read(),re.M).group(1)); mod=['ecmwf_ifs025','ecmwf_aifs025_single']
j=requests.get('https://previous-runs-api.open-meteo.com/v1/forecast',params=dict(latitude=','.join(str(v[0]) for v in S.values()),longitude=','.join(str(v[1]) for v in S.values()),hourly='precipitation_previous_day1',models=','.join(mod),start_date='2026-11-08',end_date='2026-12-28',timezone='America/Guayaquil'),timeout=50).json(); F=[]
for n,q in zip(S,j):
    h=pd.DataFrame(q['hourly']); h['time']=pd.to_datetime(h.time); h=h.set_index('time').astype(float)
    for d in pd.date_range('2026-11-08','2026-12-27'):
        w=h[(h.index>d+pd.Timedelta(hours=10))&(h.index<=d+pd.Timedelta(hours=16))]; F.append((n,d.date().isoformat(),w.sum(min_count=4).max()))
f=pd.DataFrame(F,columns=['sitio','noche','hueco']); r=pd.read_pickle(W+'regla.pkl').merge(f,on=['sitio','noche'],how='left'); print('sin dato de hueco:',int(r.hueco.isna().sum()),'de',len(r)); r['hueco']=r.hueco.fillna(0)
mx=r[mod].max(axis=1); e=r.m>0; g=r.nmm>=50; N=14
r['llueve']=r.p72-r.p72L
for t,p in (('satelite completo (ideal)',r.p72),('satelite hasta las 10:00, sin llenar',r.p72L),('satelite hasta las 10:00 + pronostico',r.p72L+r.hueco)):
    k=((p>=30)&(mx>=15))|(p>=150); pr=~k&((mx>=15)|((p>=30)&(mx>=8))|(p>=100))
    print(f"{t:40s} noches con muertos {int((k&e).sum())}/9, muertes {int(r.m[k].sum())}/{int(r.m.sum())}, Salir {k.sum()/N:.1f} noches/50, Preparar {pr.sum()/N:.1f} | de las {int(g.sum())} de 50 mm: {int((k&g).sum())} salir {int((pr&g).sum())} preparar {int((~k&~pr&g).sum())} vigilar | error medio del total {np.abs(p-r.p72).mean():.1f} mm, sesgo {(p-r.p72).mean():+.1f}")
print('lluvia real 10-16 h media',round(r.llueve.mean(),1),'pronosticada',round(r.hueco.mean(),1)); print(r[e][['sitio','noche','p72','p72L','hueco','llueve']].round(0).to_string(index=False))

# ---- cifras de la forma en que trabaja el tablero: satelite hasta las 10:00 + pronostico del dia anterior
import itertools
r['op']=r.p72L+r.hueco; r['mx2']=mx; r['d']=pd.to_datetime(r.noche); p=r.op; k=((p>=30)&(mx>=15))|(p>=150); pr=~k&((mx>=15)|((p>=30)&(mx>=8))|(p>=100))
print('avisos',int(k.sum()),'| con <5 mm',int((k&(r.nmm<5)).sum()),'| con >=20',int((k&(r.nmm>=20)).sum()),'| con >=50',int((k&g).sum()),'| por sitio',k.groupby(r.sitio).sum().to_dict()); print('fallan',r[e&~k][['sitio','noche','op','mx2']].values.tolist())
print('lluvia media de la noche: vigilar',round(r.nmm[~k&~pr].mean(),1),'preparar',round(r.nmm[pr].mean(),1),'salir',round(r.nmm[k].mean(),1))
for F in (10,12,15,18,20):
    print('margen, noche >=',F,[ (T,int(((((p>=T)&(mx>=F))|(p>=150))&e).sum()),int(r.m[((p>=T)&(mx>=F))|(p>=150)].sum()),round((((p>=T)&(mx>=F))|(p>=150)).sum()/N,1)) for T in (20,25,30,35,40)])
T={'25-27 nov':('2026-11-24','2026-11-27'),'3-6 dic':('2026-12-03','2026-12-06'),'16-18 dic':('2026-12-15','2026-12-18'),'24-25 dic':('2026-12-23','2026-12-26')}; G=list(itertools.product((20,30,40,50,60),(10,15,20,25,30),(100,150,999))); K=lambda q,x:((q.op>=x[0])&(q.mx2>=x[1]))|(q.op>=x[2]); a=b=0
for n,(x,y) in T.items():
    te=(r.d>=x)&(r.d<=y); tr=r[~te]; q=r[te]; best=max(G,key=lambda h:((K(tr,h)&(tr.m>0)).sum() if K(tr,h).mean()<=.26 else -1,-K(tr,h).mean())); o=K(q,best); a+=int((o&(q.m>0)).sum()); b+=int(q.m[o].sum()); print('sin',n,best,int((o&(q.m>0)).sum()),'/',int((q.m>0).sum()))
print('fuera de muestra:',a,'/9',b,'/',int(r.m.sum())); r.to_pickle(W+'regla_op.pkl')
