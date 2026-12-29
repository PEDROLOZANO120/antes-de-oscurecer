# Malla de 30 m por provincia (numero de parroquia) + bloques de 1000x1000 con su posicion en las teselas GFM (20 m, EPSG:27707)
import pickle,numpy as np,json,os
from shapely.affinity import translate
from shapely.geometry import box
from rasterio.features import rasterize
from rasterio.transform import from_origin
from pyproj import Transformer
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; T={'E048N066T3':(4800000,6900000),'E048N069T3':(4800000,7200000),'E051N069T3':(5100000,7200000),'E051N072T3':(5100000,7500000)}
P=pickle.load(open('datos/parroquias.pkl','rb')); tr=Transformer.from_crs(32717,27707,always_xy=True); os.makedirs('bloques',exist_ok=True); N=1000; L=[]
for k,(x0,y1,W,H) in G.items():
    q=[p for p in P if p['c'][:2]==('08' if k=='esm' else '13')]; S=[(translate(p['g'],0,1e7),p['i']+1) for p in q]; bb=np.array([s.bounds for s,_ in S]); print(k,'caja parroquias',bb[:,0].min(),bb[:,1].min(),bb[:,2].max(),bb[:,3].max(),'malla',x0,y1-H*30,x0+W*30,y1)
    M=np.lib.format.open_memmap(f'datos/par_{k}.npy','w+','uint8',(H,W)); s0=len(L)
    for j in range(0,H,N):
        for i in range(0,W,N):
            h,w=min(N,H-j),min(N,W-i); X0,Y1=x0+i*30,y1-j*30; b=box(X0,Y1-h*30,X0+w*30,Y1); s=[(g,v) for g,v in S if g.intersects(b)]
            if not s: continue
            a=rasterize(s,(h,w),0,transform=from_origin(X0,Y1,30,30),dtype='uint8'); M[j:j+h,i:i+w]=a; f=np.flatnonzero(a)
            if not len(f): continue
            r,c=np.divmod(f,w); ex,ey=tr.transform(X0+15+c*30,Y1-15-r*30); tz={}
            for t,(tx,ty) in T.items():
                C=np.floor((ex-tx)/20).astype(int); R=np.floor((ty-ey)/20).astype(int); d=(C>=0)&(C<15000)&(R>=0)&(R<15000)
                if d.any(): c0,r0=int(C[d].min()),int(R[d].min()); tz[t]=(c0,r0,int(C[d].max())-c0+1,int(R[d].max())-r0+1,np.flatnonzero(d).astype('int32'),(R[d]-r0).astype('int16'),(C[d]-c0).astype('int16'))
            b=f'{k}_{j//N}_{i//N}'; pickle.dump(dict(b=b,k=k,j=j,i=i,h=h,w=w,f=f.astype('int32'),par=a.ravel()[f],tz=tz),open(f'bloques/{b}.pkl','wb')); L.append((b,len(f),list(tz)))
    M.flush(); print(k,len(L)-s0,'bloques',round(sum(z[1] for z in L[s0:])*9e-4),'km2')
json.dump(L,open('datos/bloques.json','w'))
import collections; print(collections.Counter(t for z in L for t in z[2]))
