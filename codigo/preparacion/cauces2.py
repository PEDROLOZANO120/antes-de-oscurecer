# Distancia y altura de cada edificacion a la quebrada mediana (1,5-80 km2) y al rio (>80 km2) mas cercanos
import numpy as np,pandas as pd,json,time,sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from rutas import DATOS as W; t=time.time()
Z={'esmS':'esm','esmN':'esm','mann':'mann','mans':'mans'}; out=[]
for sal,nom in Z.items():
    c=np.load(W+f'caucec_{sal}.npz'); m=c['m']; ij=c['ij']; a=c['a']; mj=json.load(open(W+f'cop_{nom}.json')); f0=int(round((mj['y1']-m[1])/30))
    z=np.maximum(np.array(np.load(W+f'cop_{nom}.npy',mmap_mode='r')[f0:f0+ij[:,0].max()+3]),0).astype('float32'); z=gaussian_filter(z,1.0)
    x=m[0]+ij[:,1]*30+15; y=m[1]-ij[:,0]*30-15; zc=z[ij[:,0],ij[:,1]]; del z
    b=pd.read_pickle(W+f'edif_expc_{sal}.pkl'); P=np.c_[b.x,b.y]
    for nm,k in(('m',(a>=1.5)&(a<=80)),('r',a>80)):
        if k.sum()<5: b['d'+nm]=9999.; b['h'+nm]=999.; b['a'+nm]=0.; continue
        d,i=cKDTree(np.c_[x[k],y[k]]).query(P,k=6,distance_upper_bound=600); ok=np.isfinite(d); i2=np.where(ok,i,0); h=np.where(ok,b.z.values[:,None]-zc[k][i2],999);
        # de los 6 puntos de cauce mas cercanos usa el mas alto (agua que se desborda aguas arriba) a menos de 1,6 veces la distancia minima
        val=ok&(d<=1.6*d[:,:1]+30); hh=np.where(val,h,999).min(axis=1); b['d'+nm]=np.where(ok[:,0],d[:,0],9999.).round(0); b['h'+nm]=hh.round(1); b['a'+nm]=np.where(ok[:,0],a[k][i2[:,0]],0).round(1)
    out.append(b); print(sal,len(b),round(time.time()-t,1),'s',flush=True)
pd.concat(out,ignore_index=True).to_pickle(W+'edif_todo.pkl')
