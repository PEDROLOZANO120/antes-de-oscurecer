# ¿El mapa pinta los sitios donde la tierra o una quebrada ya se movio, y los que el COE mando evacuar?
# Cuenta todas las edificaciones del circulo de cada sitio, pintadas o no, y las compara con todo su canton
import pandas as pd,numpy as np
from pyproj import Transformer
from rutas import DATOS as D
from previos import PRE
T=Transformer.from_crs(4326,32717,always_xy=True); g=pd.read_pickle(D+'unidades2.pkl'); b=pd.read_pickle(D+'edif_final.pkl')[['x','y','k','ang','H']]; b['nv']=g.nv.reindex(b.k).fillna(0).values; b['c']=b.k.str[:4]
C=b.groupby('c').nv.agg(alto=lambda v:100*(v>=2).mean(),algo=lambda v:100*(v>=1).mean()); F=[]
for c,n,la,lo,R,t,mv,q,_ in PRE:
    x,y=T.transform(lo,la); s=b[np.hypot(b.x-x,b.y-y)<=R]; F.append(dict(canton=c,sitio=n,tipo=t,ya_se_movio=mv,casas=len(s),alto=100*(s.nv>=2).mean(),alto_canton=C.alto[c],algo=100*(s.nv>=1).mean(),algo_canton=C.algo[c],ang_p90=s.ang.quantile(.9) if len(s) else np.nan))
F=pd.DataFrame(F).sort_values(['ya_se_movio','tipo','canton'],ascending=[False,True,True]); print(F.round(0).to_string(index=False))
for a,k in(('ya se movio, ladera',(F.ya_se_movio==1)&(F.tipo=='ladera')),('ya se movio, quebrada',(F.ya_se_movio==1)&(F.tipo=='quebrada')),('inundacion',F.tipo=='inundación'),('orden o riesgo, ladera',(F.ya_se_movio==0)&(F.tipo=='ladera'))): q=F[k]; print(f"{a:24s} sitios {len(q)} | alto o mayor: por encima del canton en {(q.alto>q.alto_canton).sum()} | casas pintadas alto o mayor {np.average(q.alto,weights=q.casas):.0f}% contra {np.average(q.alto_canton,weights=q.casas):.0f}% del canton")
