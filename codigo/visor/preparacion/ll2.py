# ¿Cuanto exagera el satelite frente a los pluviometros? y ¿que receta acierta mas en las estaciones de Manabi?
import numpy as np,pandas as pd
import os; D=os.environ['ESTACIONES_48H']+'/'; E=pd.read_csv(D+'inamhi_estaciones.csv').set_index('clave'); V=pd.read_csv(D+'ventanas_estaciones.csv',parse_dates=['fecha']); M=['ecmwf_ifs025','gfs_global','icon_global','ecmwf_aifs025_single']
T=[];A=[]
for p in('p1','p2','p3'): z=np.load(f'../lluvia/{p}.npz'); T.append(z['t']); A.append(z['mmh'])
T=pd.DatetimeIndex(np.concatenate(T))-pd.Timedelta('5h'); A=np.concatenate(A); u=~T.duplicated(); T,A=T[u],A[u]; o=np.argsort(T); T,A=T[o],A[o]
S=[]
for i,v in V.iterrows():
    e=E.loc[v.clave]; r=int((1.5-e.latitud)/.1); c=int((e.longitud+81.2)/.1)
    if not(0<=r<35 and 0<=c<24): S.append(np.nan); continue
    a=v.fecha+pd.Timedelta('7h'); q=(T>=a)&(T<a+pd.Timedelta('48h')); S.append(A[q,r,c].sum()/2 if q.sum()>=94 else np.nan)
V['s']=S; V=V.join(E[['provincia','canton','latitud','longitud']],on='clave'); W=V.dropna(subset=['s']); print('ventanas con satelite',len(W),'estaciones',W.clave.nunique())
for n,g in [('todas',W)]+list(W.groupby('provincia')): print(f"{n:14s} n {len(g):4d} pluviometro {g.y.mean():5.1f} satelite {g.s.mean():5.1f} razon sat/pluv {g.s.sum()/g.y.sum():.2f} | modelos/pluv {g.x.sum()/g.y.sum():.2f} | corr sat {g.s.corr(g.y,method='spearman'):.2f} modelos {g.x.corr(g.y,method='spearman'):.2f}")
V.to_pickle('datos/v_est.pkl')
m=V[V.provincia.isin(['MANABI'])]; print('Manabi: por modelo, razon con pluviometro y correlacion',{k[:9]:(round(m[k].sum()/m.y.sum(),2),round(m[k].corr(m.y,method='spearman'),2)) for k in M+['x','b','nota']})
print('error absoluto medio en Manabi: decir la mediana',round(np.abs(m.y-m.y.median()).mean(),1),'| x',round(np.abs(m.x-m.y).mean(),1),'| x*F',round(np.abs(m.x*m.y.sum()/m.x.sum()-m.y).mean(),1),'| nota',round(np.abs(m.nota-m.y).mean(),1),'| 0.762 b',round(np.abs(.762*m.b-m.y).mean(),1))
# media por dia de las estaciones de Manabi: ahi se ve si acierta el dia
d=m.groupby('fecha')[['y','x','s']+M].mean(); print('dia a dia (media de las 8):',{k[:9]:round(d[k].corr(d.y,method='spearman'),2) for k in M+['x','s']}); print(d.round(0).astype(int,errors='ignore').to_string())
