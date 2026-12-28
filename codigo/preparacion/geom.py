# Poligonos de manzanas simplificados y codificados; mide el peso
import geopandas as gpd,pandas as pd,numpy as np,time,pickle,sys
pd.options.future.infer_string=False
from rutas import DATOS as W
p=sys.argv[1]; t=time.time()
g=gpd.read_file(W+f'man_a_{p}.gpkg',columns=['man']); g=g[g.man.notna()]; print(p,len(g),g.crs.to_epsg(),round(time.time()-t,1),'s')
g=g.explode(index_parts=False); g['geometry']=g.geometry.simplify(4); nv=g.geometry.count_coordinates(); print('partes',len(g),'vertices',int(nv.sum()),'media',round(nv.mean(),1))
b=g.bounds; w=(b.maxx-b.minx).clip(0); print('ancho manzana p50/p95/max',np.percentile(w,[50,95,99,100]).round(0))
out={}
for m,q in zip(g.man,g.geometry):
    c=np.asarray(q.exterior.coords)[:-1]; out.setdefault(m,[]).append(c.round(0).astype('int32'))
pickle.dump(out,open(W+f'poli_{p}.pkl','wb')); print('listo',round(time.time()-t,1),'s')
c=g.man.str[:4].value_counts(); print(c.to_dict())
