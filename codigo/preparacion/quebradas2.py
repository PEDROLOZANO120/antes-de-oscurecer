# Quebradas por acumulacion de flujo: para cada edificacion, distancia y altura sobre la quebrada mas cercana y area que drena
import sys,json,time,numpy as np,pandas as pd,numba as nb
from scipy.ndimage import gaussian_filter,distance_transform_edt
from rutas import DATOS as W
@nb.njit(cache=True)
def inunda(z):
    n,m=z.shape; N=n*m; f=z.ravel().copy(); par=np.full(N,-1,np.int32); vis=np.zeros(N,np.uint8); orden=np.empty(N,np.int32); k=0
    hv=np.empty(N//2+10,np.float32); hi=np.empty(N//2+10,np.int32); s=0
    for c in range(N):
        i=c//m; j=c%m
        if i==0 or j==0 or i==n-1 or j==m-1 or f[c]<=0:
            # semilla: borde o mar con vecino en tierra
            sem=(i==0 or j==0 or i==n-1 or j==m-1)
            if not sem:
                for a in(-1,0,1):
                    for b in(-1,0,1):
                        if f[(i+a)*m+j+b]>0: sem=True
            vis[c]=1
            if sem:
                p=s; s+=1
                while p>0:
                    q=(p-1)>>1
                    if hv[q]<=f[c]: break
                    hv[p]=hv[q]; hi[p]=hi[q]; p=q
                hv[p]=f[c]; hi[p]=c
    while s>0:
        c=hi[0]; v=hv[0]; s-=1; lv=hv[s]; li=hi[s]; p=0
        while True:
            q=2*p+1
            if q>=s: break
            if q+1<s and hv[q+1]<hv[q]: q+=1
            if hv[q]>=lv: break
            hv[p]=hv[q]; hi[p]=hi[q]; p=q
        hv[p]=lv; hi[p]=li
        orden[k]=c; k+=1; i=c//m; j=c%m
        for a in(-1,0,1):
            for b in(-1,0,1):
                ii=i+a; jj=j+b
                if (a==0 and b==0) or ii<0 or jj<0 or ii>=n or jj>=m: continue
                d=ii*m+jj
                if vis[d]: continue
                vis[d]=1; par[d]=c
                if f[d]<=v: f[d]=v+1e-3
                w=f[d]; p=s; s+=1
                while p>0:
                    q=(p-1)>>1
                    if hv[q]<=w: break
                    hv[p]=hv[q]; hi[p]=hi[q]; p=q
                hv[p]=w; hi[p]=d
    return par,orden[:k],f
@nb.njit(cache=True)
def acumula(par,orden):
    A=np.ones(par.size,np.float32)
    for t in range(orden.size-1,-1,-1):
        c=orden[t]
        if par[c]>=0: A[par[c]]+=A[c]
    return A
@nb.njit(cache=True)
def arriba(par,orden,z):
    M=z.copy(); L=np.zeros(par.size,np.float32); m=orden.size
    for t in range(m-1,-1,-1):
        c=orden[t]; p=par[c]
        if p>=0:
            if M[c]>M[p]: M[p]=M[c]
            q=L[c]+1.2
            if q>L[p]: L[p]=q
    return M,L
@nb.njit(cache=True)
def hand(par,orden,A,z,umbral):
    H=np.full(par.size,-1,np.float32); r=np.full(par.size,-1,np.int32)
    for t in range(orden.size):
        c=orden[t]
        if A[c]>=umbral or par[c]<0: r[c]=c; H[c]=0
        else: r[c]=r[par[c]]; H[c]=max(z[c]-z[r[c]],0)
    return H,r
nom=sys.argv[1]; t=time.time(); m=json.load(open(W+f'cop_{nom}.json')); y0,y1,sal=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; f0=max(int((m['y1']-y1-8000)/30),0); f1=int((m['y1']-y0+8000)/30)
z=np.maximum(np.array(np.load(W+f'cop_{nom}.npy',mmap_mode='r')[f0:f1]),0).astype('float32'); m['y1']-=30*f0; mar=z<=0; z=gaussian_filter(z,1.0).astype('float32'); z[mar]=0
par,orden,f=inunda(z); del f; A=acumula(par,orden); print(nom,'flujo',round(time.time()-t,1),'s; area max km2',round(A.max()*9e-4,0),flush=True)
z1=z.ravel(); U=0.2/9e-4                                  # quebrada: desde 0,2 km2 (20 ha) de cuenca
H,r=hand(par,orden,A,z1,U); km2=(A*9e-4).astype('float32').reshape(z.shape); H=H.reshape(z.shape)
cauce=(km2>=0.2)&~mar; dist,(ii,jj)=distance_transform_edt(~cauce,return_indices=True); dist=(dist*30).astype('float32')
Mz,Lc=arriba(par,orden,z1); mel=((Mz-z1)/np.sqrt(A*900.)).astype('float32').reshape(z.shape); Lk=(Lc*0.03).astype('float32').reshape(z.shape)
del Mz,Lc,A; b=pd.read_pickle(W+f'edif_cop_{nom}.pkl'); b=b[(b.y>=y0)&(b.y<y1)].copy(); j=((b.x.values-m['x0'])/30).astype(int); i=((m['y1']-b.y.values)/30).astype(int)
b['dq']=dist[i,j]; I,J=ii[i,j],jj[i,j]; b['aq']=km2[I,J].round(2); b['hq']=(z[i,j]-z[I,J]).round(1); b['mel']=mel[I,J].round(2); b['lon']=Lk[I,J].round(1); b['hand']=H[i,j].round(1); b['a_dren']=km2[r.reshape(z.shape)[i,j]//z.shape[1],r.reshape(z.shape)[i,j]%z.shape[1]].round(2)
b.to_pickle(W+f'edif_expc_{sal}.pkl'); np.savez_compressed(W+f'caucec_{sal}.npz',m=np.array([m['x0'],m['y1']]),ij=np.argwhere(cauce).astype('int32'),a=km2[cauce].astype('float32'))
print('Melton de la quebrada mas cercana, p50/75/90:',np.percentile(b.mel[(b.dq<=60)&(b.aq<50)],[50,75,90]).round(2)); print(nom,'total',round(time.time()-t,1),'s | edificaciones a <=60 m y <=5 m sobre una quebrada de 0,2-50 km2:',int(((b.dq<=60)&(b.hq<=5)&(b.aq<50)).sum()),'de',len(b))
