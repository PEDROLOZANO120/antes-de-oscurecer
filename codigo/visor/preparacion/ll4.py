# Receta final de lluvia: factor y curvas de probabilidad, y como habria acertado por dia
import numpy as np,pandas as pd,json; from sklearn.linear_model import LogisticRegression
V=pd.read_pickle('datos/v_est.pkl').dropna(subset=['y','x']); z=V[V.provincia.isin(['MANABI','SANTO DOMINGO'])|V.clave.isin(['M5284_66894','M5285_66896','M5289_66905','HM018_66883'])].copy(); g=z[z.provincia=='MANABI']; sd=z[z.provincia=='SANTO DOMINGO']
F=g.y.sum()/g.x.sum(); print('factor Manabi %.3f'%F,'Santo Domingo %.3f'%(sd.y.sum()/sd.x.sum()),'todas %.3f'%(z.y.sum()/z.x.sum()),'estaciones Manabi',g.clave.nunique(),'ventanas',len(g),'fechas',g.fecha.min().date(),g.fecha.max().date())
# intervalo del factor remuestreando fechas
r=np.random.default_rng(0); D=g.fecha.unique(); fs=[(lambda q:q.y.sum()/q.x.sum())(pd.concat([g[g.fecha==d] for d in r.choice(D,len(D))])) for _ in range(300)]; print('factor, 90 %% entre %.2f y %.2f'%tuple(np.percentile(fs,[5,95])))
C={}
for u in(20,30,50,80):
    m=LogisticRegression(C=1).fit(np.sqrt(z[['x']]),z.y>=u); C[u]=[round(float(m.intercept_[0]),3),round(float(m.coef_[0][0]),4)]; print(u,C[u],{x:round(1/(1+np.exp(-(C[u][0]+C[u][1]*np.sqrt(x)))),2) for x in(5,10,20,30,40,60,80,100)},'frecuencia',round((z.y>=u).mean(),2))
# rango: residuo relativo por nivel de x (percentiles 10 y 90 de y entre los 100 casos con x parecido)
for x in(10,20,30,40,60,80): q=z.iloc[np.argsort(np.abs(np.sqrt(z.x)-np.sqrt(x)).values)[:100]]; print('x',x,'p10 %.0f mediana %.0f p90 %.0f'%tuple(np.percentile(q.y,[10,50,90])),'media %.0f'%q.y.mean())
d=g.groupby('fecha')[['x','y']].mean(); print('media de las estaciones por fecha: corr %.2f'%d.x.corr(d.y),'error medio %.1f'%np.abs(d.x*F-d.y).mean(),'frente a decir siempre la media %.1f'%np.abs(d.y-d.y.mean()).mean()); json.dump(C,open('datos/lluvia_coef.json','w'))
