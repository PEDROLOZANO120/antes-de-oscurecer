# Edificaciones y personas en la malla del visor: indice de bloque, pixel y personas (gente de su manzana o localidad repartida entre sus edificios)
import pandas as pd,numpy as np,json,pickle
E=pd.read_pickle('../datos/edif_final.pkl'); print(E.shape,list(E.columns)); U=pd.read_pickle('../datos/unidades2.pkl'); print(E.iloc[:2].T.to_string())
k=np.where(E.man.isin(U.index),E.man,np.where(E['loc'].isin(U.index),E['loc'],'')) if 'loc' in E else E.man; print('edificios con unidad',(k!='').mean().round(4)); n=pd.Series(k).value_counts(); p=(U.pers/n.reindex(U.index)).fillna(0); print('personas repartidas',round((p*n.reindex(U.index)).sum()),'de',U.pers.sum())
o=pd.DataFrame({'x':E.x.astype('float32').values,'y':(E.y-9e6).astype('float32').values,'p':pd.Series(k).map(p).fillna(0).astype('float32').values}); G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}
u=pd.Series(k).map(pd.Series(np.arange(len(U)),index=U.index)).fillna(-1).astype('int32').values; pr=np.where(pd.Series(k).str[:2]=='08','esm','man'); R={}
for q,(x0,y1,W,H) in G.items():
    z=pr==q; c=((E.x.values[z]-x0)/30).astype('int32'); r=((y1-E.y.values[z])/30).astype('int32'); ok=(c>=0)&(r>=0)&(c<W)&(r<H); print(q,z.sum(),'fuera',(~ok).sum()); R[q]=dict(px=(r*W+c)[ok].astype('int32'),p=o.p.values[z][ok],u=u[z][ok])
pickle.dump(R,open('datos/puntos.pkl','wb')); print({q:(len(v['px']),round(float(v['p'].sum()))) for q,v in R.items()})
