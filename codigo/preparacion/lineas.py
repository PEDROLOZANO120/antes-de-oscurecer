# Quebradas y rios como lineas simplificadas, cerca de donde vive gente
import pickle,numpy as np,pandas as pd,time
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from rutas import DATOS as D; t0=time.time()
g=pd.read_pickle(D+'unidades2.pkl'); tr=cKDTree(np.c_[g.x,g.y]); Ls=pickle.load(open(D+'cauces_l.pkl','rb')); out=[]
YR=[(9995010,10103000),(10103000,10166010),(9913000,10020000),(9800010,9913000)]
for (ij,a,m),(y0,y1) in zip(Ls,YR):
    x=m[0]+ij[:,1]*30+15; y=m[1]-ij[:,0]*30-15; k=(a>=.6)&(y>=y0)&(y<y1); ij,a,x,y=ij[k],a[k],x[k],y[k]; d,_=tr.query(np.c_[x,y],distance_upper_bound=700); k=np.isfinite(d); ij,a,x,y=ij[k],a[k],x[k],y[k]
    n,mm=ij.max(0)+2; ix=np.full((n+1,mm+1),-1,np.int32); ix[ij[:,0],ij[:,1]]=np.arange(len(a)); best=np.full(len(a),-1); ba=np.full(len(a),np.inf)
    for dr in(-1,0,1):
        for dc in(-1,0,1):
            if dr==0 and dc==0: continue
            q=ix[np.clip(ij[:,0]+dr,0,n),np.clip(ij[:,1]+dc,0,mm)]; aq=np.where(q>=0,a[q],np.inf); v=(q>=0)&(aq>a)&(aq<ba); best[v]=q[v]; ba[v]=aq[v]
    cl=np.where(a>80,2,np.where(a>=1.5,1,0)); hijo=np.zeros(len(a),bool); hijo[best[best>=0]]=True; vis=np.zeros(len(a),bool)
    for h in np.concatenate([np.where(~hijo)[0]]):
        c=h; L=[(x[c],y[c])]; k0=cl[c]; vis[c]=True
        while best[c]>=0:
            nx=best[c];
            if cl[nx]!=k0:
                L.append((x[nx],y[nx]));
                if len(L)>2: out.append((k0,L))
                L=[(x[nx],y[nx])]; k0=cl[nx]
                if vis[nx]: L=[]; break
                vis[nx]=True; c=nx; continue
            L.append((x[nx],y[nx]));
            if vis[nx]: break
            vis[nx]=True; c=nx
        if len(L)>2: out.append((k0,L))
    print(len(a),'celdas',len(out),'lineas',round(time.time()-t0,1),'s',flush=True)
F=[]
for k,L in out:
    s=LineString(L).simplify(18); c=np.asarray(s.coords).round(0).astype(int)
    if s.length>=90: F.append((k,c))
mid=np.array([c[len(c)//2] for _,c in F]); _,i=tr.query(mid); can=g.index.str[:4].values[i]; pickle.dump((F,can),open(D+'lineas.pkl','wb')); print('lineas',len(F),'vertices',sum(len(c) for _,c in F),round(time.time()-t0,1),'s')
