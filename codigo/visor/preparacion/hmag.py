# ¿La altura sobre el rio distingue las zonas que el mapa oficial marca como inundables? Lleva HAND a la malla del visor y compara
import numpy as np,json,time
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; F={'esm':['esm'],'man':['mann','mans']}; t=time.time()
for k,(x0,y1,W,H) in G.items():
    par=np.load(f'datos/par_{k}.npy',mmap_mode='r'); mg=np.load(f'datos/mag_{k}.npy',mmap_mode='r'); O={}
    for u in(5,20,80,'acu'):
        o=np.full((H,W),255 if u!='acu' else 0,'uint8')
        for n in F[k]:
            m=json.load(open(f'../datos/cop_{n}.json')); a=np.load(f'datos/hand_{n}_{u}.npy' if u!='acu' else f'datos/acu_{n}.npy',mmap_mode='r'); c=int(round((m['x0']-x0)/30)); r=int(round((y1-m['y1'])/30));
            # donde se solapan los dos relieves de Manabi manda el que tiene el punto mas lejos de su borde
            r0,r1=max(0,r),min(H,r+a.shape[0]); c0,c1=max(0,c),min(W,c+a.shape[1])
            if n=='mann': r1=min(r1,int((y1-9912500)/30))
            if n=='mans': r0=max(r0,int((y1-9912500)/30))
            o[r0:r1,c0:c1]=a[r0-r:r1-r,c0-c:c1-c]
        np.save(f'datos/h{u}_{k}.npy' if u!='acu' else f'datos/acu_{k}v.npy',o); O[u]=o
    z=par[:]>0; q=mg[:][z]
    for u in(5,20,80):
        v=O[u][z].astype('int16'); print(k,'cuenca >=',u,'km2 | % con altura <=1,2,3,5,10 m por clase MAG:',{n:[round(100*(v[q==c]<=l).mean()) for l in(10,20,30,50,100)] for c,n in((0,'s/e'),(1,'sin'),(2,'baja'),(3,'media'),(4,'alta'))},'%.0f s'%(time.time()-t))
