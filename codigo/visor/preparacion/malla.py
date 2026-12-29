# Malla de 30 m de cada provincia con el numero de parroquia, y bloques de 30 km con su cruce a la cuadricula de los mapas GFM
import json,gzip,base64,numpy as np,pickle,os
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
from rasterio.features import rasterize
from rasterio.transform import from_origin
from pyproj import Transformer
G={'esm':(575010,10166010,5700,6767),'man':(505020,10045020,5000,9400)}
J=json.loads(gzip.decompress(base64.b64decode(open('../datos/limites.json').read())))
print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in J.items()}); print([str(x)[:120] for x in J['p'][:2]],[str(x)[:100] for x in J['c'][:2]])
A=[]
for v in J['a']: a=np.array(v[1:],'int64').reshape(-1,2).cumsum(0); A.append(a)
print('arcos',len(A),'caja',np.vstack(A).min(0),np.vstack(A).max(0))
def anillo(r):
    P=[]
    for q in r: a=A[~q][::-1] if q<0 else A[q]; P.append(a if not P else a[1:])
    return np.vstack(P)
import sys
P=[]
for i,p in enumerate(J['p']):
    S=[Polygon(anillo(r)) for r in p[6]] if isinstance(p[6][0],list) else [Polygon(anillo(p[6]))]
    S=sorted((s.buffer(0) for s in S),key=lambda s:-s.area); g=S[0]
    for s in S[1:]: g=g.difference(s) if g.contains(s.representative_point()) else g.union(s)
    P.append(dict(i=i,c=p[0],n=p[1],u=p[2],g=g))
print(len(P),'parroquias; km2 por provincia',{q:round(sum(p['g'].area for p in P if p['c'][:2]==q)/1e6) for q in('08','13')}); pickle.dump(P,open('datos/parroquias.pkl','wb')); print(P[0]['g'].bounds,P[0]['c'],P[0]['n'])
