# ¿Que receta de pronostico de 48 h acierta mejor en las estaciones de Manabi y vecinas? Prueba por fechas (se deja fuera la fecha y sus vecinas)
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
V=pd.read_pickle('datos/v_est.pkl'); M=['ecmwf_ifs025','gfs_global','icon_global','ecmwf_aifs025_single']; V=V.dropna(subset=['y','x'])
z=V[V.provincia.isin(['MANABI'])|V.provincia.eq('SANTO DOMINGO')|V.clave.isin(['M5284_66894','M5285_66896','M5289_66905','HM018_66883'])].reset_index(drop=True); z['m']=z.provincia.eq('MANABI')
print('ventanas',len(z),'de Manabi',z.m.sum(),'fechas',z.fecha.nunique()); d=(z.fecha-z.fecha.min()).dt.days.values; z['reg']=z.groupby('fecha').x.transform('mean')
def cv(f):
    o=np.full(len(z),np.nan)
    for k in np.unique(d): te=d==k; tr=np.abs(d-k)>=2; o[te]=f(z[tr],z[te])
    return o
mae=lambda p,q=z.m.values:round(np.abs(p-z.y)[q].mean(),1); rm=lambda p,q=z.m.values:round(np.sqrt(((p-z.y)[q]**2).mean()),1)
R={'mediana fija':lambda a,b:np.full(len(b),a[a.m].y.median()),'media fija':lambda a,b:np.full(len(b),a[a.m].y.mean()),'x':lambda a,b:b.x.values,'x*F (Manabi)':lambda a,b:b.x.values*a[a.m].y.sum()/a[a.m].x.sum(),'raiz (regresion)':lambda a,b:np.polyval(np.polyfit(np.sqrt(a.x),np.sqrt(a.y),1),np.sqrt(b.x))**2}
for c in(0,.4,.7,1): R[f'contraste {c}']=lambda a,b,c=c:(b.reg+c*(b.x-b.reg)).values*a[a.m].y.sum()/a[a.m].x.sum()
for k in M: R[k[:9]+'*F']=lambda a,b,k=k:b[k].values*a[a.m].y.sum()/a[a.m][k].sum()
for n,f in R.items(): p=cv(f); print(f'{n:18s} error medio Manabi {mae(p)} | raiz {rm(p)} | corr {np.corrcoef(p[z.m],z.y[z.m])[0,1]:.2f}')
for u in(20,30,50):
    e=(z.y>=u).astype(int).values; g=z.m.values
    base=cv(lambda a,b:np.full(len(b),(a[a.m].y>=u).mean())); br=lambda p:np.mean((p[g]-e[g])**2)
    for n,h in(('sqrt x',lambda q:np.c_[np.sqrt(q.x)]),('sqrt x y region',lambda q:np.c_[np.sqrt(q.reg),np.sqrt(q.x)])):
        p=cv(lambda a,b:LogisticRegression(C=1).fit(h(a),a.y>=u).predict_proba(h(b))[:,1]); print(u,'mm',n,'frecuencia',round(e[g].mean(),2),'Brier base',round(br(base),3),'modelo',round(br(p),3),'mejora %.0f %%'%(100*(1-br(p)/br(base))),'AUC',round(roc_auc_score(e[g],p[g]),2),'| tabla',[(round(p[g][(p[g]>=a)&(p[g]<b)].mean(),2),round(e[g][(p[g]>=a)&(p[g]<b)].mean(),2),int(((p[g]>=a)&(p[g]<b)).sum())) for a,b in((0,.3),(.3,.5),(.5,.7),(.7,1.01)) if ((p[g]>=a)&(p[g]<b)).any()])
