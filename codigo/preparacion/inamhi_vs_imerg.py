# Compara la lluvia del satelite (IMERG) con las estaciones del INAMHI ya descargadas
import json,glob,numpy as np,pandas as pd
from rutas import BASE as W,ESTACIONES
st={};ser={}
for f in sorted(glob.glob(ESTACIONES)):
    d=json.load(open(f,encoding='utf8'))
    for e in d['estaciones']: st[e['clave']]=(float(e['latitud']),float(e['longitud']),e.get('codigo'),e.get('estacion') or e.get('nombre') or e.get('punto_obs') or '')
    for k,v in d['series'].items():
        for t,x in v:
            if x is not None: ser.setdefault(k,{})[pd.Timestamp(t).tz_localize(None)]=float(x)
T=[];M=[]
for p in('p1','p2','p3'):
    z=np.load(W+f'lluvia/{p}.npz',allow_pickle=True); T+=list(pd.to_datetime(z['t'].astype(str))); M.append(z['mmh'])
M=np.concatenate(M); T=pd.DatetimeIndex(T).tz_localize(None) if pd.DatetimeIndex(T).tz is not None else pd.DatetimeIndex(T)
o=np.argsort(T); T=T[o]; M=M[o]; u=~T.duplicated(); T=T[u]; M=M[u]
filas=[]; horas=[]
for k,(la,lo,cod,nom) in st.items():
    r=int((1.5-la)/.1); c=int((lo+81.2)/.1)
    if not(0<=r<M.shape[1] and 0<=c<M.shape[2]) or k not in ser: continue
    g=pd.Series(ser[k]).sort_index(); i=pd.Series(M[:,r,c]/2,index=T).resample('1h').sum()
    a=pd.concat([g.rename('g'),i.rename('i')],axis=1).dropna()
    if len(a)<200: continue
    n=a.copy(); L=n.index-pd.Timedelta(hours=5); n['noche']=(L-pd.Timedelta(hours=18)).date; n['h']=(L-pd.Timedelta(hours=18)).hour; n=n[n.h<14]
    q=n.groupby('noche').agg(g=('g','sum'),i=('i','sum'),c=('g','size'),g1=('g','max'),i1=('i','max')); q=q[q.c>=13]; q['est']=cod
    q['g3']=n.groupby('noche').g.apply(lambda s:s.rolling(3).sum().max()); q['i3']=n.groupby('noche').i.apply(lambda s:s.rolling(3).sum().max())
    filas.append(q); horas.append((cod,nom,la,lo,len(a),a.g.sum(),a.i.sum()))
q=pd.concat(filas); h=pd.DataFrame(horas,columns=['cod','nom','la','lo','n','g','i']); print(h.round(1).to_string()[:3500])
print('noches-estacion',len(q),'| suma estaciones',round(q.g.sum()),'mm, satelite',round(q.i.sum()),'mm | correlacion noche',round(q.g.corr(q.i),2),'spearman',round(q.g.corr(q.i,method='spearman'),2),'| max3h r',round(q.g3.corr(q.i3),2))
for A in(30,50,70):
    G=q.g>=A
    for B in(20,30,50):
        I=q.i>=B; print(f'noche estacion>={A} ({G.sum()}): satelite>={B} acierta {int((G&I).sum())}, se le pasan {int((G&~I).sum())}, falsas {int((~G&I).sum())}')
for A in(30,40):
    G=q.g3>=A
    for B in(20,30,40): I=q.i3>=B; print(f'3 h estacion>={A} ({G.sum()}): satelite 3h>={B} acierta {int((G&I).sum())}, falla {int((G&~I).sum())}, falsas {int((~G&I).sum())}')
print(q.sort_values('g',ascending=False).head(14).round(0).to_string())
