# Lluvia de 48 h: cuatro modelos contra satelite (29 cantones) y contra estaciones de Manabi y vecinas
import numpy as np,pandas as pd,json
M=['ecmwf_ifs025','gfs_global','icon_global','ecmwf_aifs025_single']; C=json.load(open('../datos/cantones.json',encoding='utf8')); CI={c['c']:c for c in C}
T=[];A=[]
for p in('p1','p2','p3'): z=np.load(f'../lluvia/{p}.npz'); T.append(z['t']); A.append(z['mmh'])
T=pd.DatetimeIndex(np.concatenate(T))-pd.Timedelta('5h'); A=np.concatenate(A); u=~T.duplicated(); T,A=T[u],A[u]; o=np.argsort(T); T,A=T[o],A[o]
def sat(cel): return pd.Series(np.nanmean([A[:,i,j]/2 for i,j in cel if j<24],0),index=T)
h=pd.read_pickle('datos/prev29.pkl'); R=[]
for c,g in h.groupby('c'):
    g=g.set_index('time'); z=CI[c]['z']; s0=sat([(z[0][0],z[0][1])]); s=sat([(q[0],q[1]) for q in z])
    for d in pd.date_range('2026-11-05','2026-12-25'):
        a=d+pd.Timedelta('7h'); w1=g[(g.index>a)&(g.index<=a+pd.Timedelta('24h'))]; w2=g[(g.index>a+pd.Timedelta('24h'))&(g.index<=a+pd.Timedelta('48h'))]; q=(s.index>=a)&(s.index<a+pd.Timedelta('48h'))
        if q.sum()<94 or len(w2)<24: continue
        R.append(dict(c=c,d=d,p0=s0[q].sum(),p=s[q].sum(),**{m:w1['d1_'+m].sum()+w2['d2_'+m].sum() for m in M}))
R=pd.DataFrame(R); R['x']=R[M].mean(axis=1); R['pr']=R.c.str[:2]; R.to_pickle('datos/v48.pkl'); print(len(R),'ventanas')
for n,g in list(R.groupby('pr'))+[('todas',R)]:
    print(n,'satelite medio',round(g.p.mean(),1),'| modelos',{m[:9]:round(g[m].mean(),1) for m in M+['x']},'| corr',{m[:9]:round(g[m].corr(g.p,method='spearman'),2) for m in M+['x']},'| error del promedio x F',round(np.abs(g.x*g.p.sum()/g.x.sum()-g.p).mean(),1),'F',round(g.p.sum()/g.x.sum(),2),'error de decir siempre la media',round(np.abs(g.p-g.p.median()).mean(),1))
# dentro del dia: ¿los modelos distinguen que canton recibe mas?
q=R.copy(); q['xa']=q.x-q.groupby(['pr','d']).x.transform('mean'); q['pa']=q.p-q.groupby(['pr','d']).p.transform('mean'); print('contraste entre cantones: pendiente',{k:round((g.xa*g.pa).sum()/(g.xa**2).sum(),2) for k,g in q.groupby('pr')},'corr',{k:round(g.xa.corr(g.pa),2) for k,g in q.groupby('pr')})
import os; D=os.environ['ESTACIONES_48H']+'/'; E=pd.read_csv(D+'inamhi_estaciones.csv').set_index('clave'); V=pd.read_csv(D+'ventanas_estaciones.csv',parse_dates=['fecha']); V=V.join(E[['punto_obs','provincia','canton','latitud','longitud']],on='clave')
g=V.groupby(['provincia','canton','clave']).apply(lambda q:pd.Series(dict(n=len(q),y=q.y.mean(),x=q.x.mean(),F=q.y.sum()/q.x.sum(),r=q.x.corr(q.y,method='spearman'),lat=q.latitud.iloc[0],lon=q.longitud.iloc[0])),include_groups=False); print(g.round(2).to_string())
