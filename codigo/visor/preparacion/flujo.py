import numpy as np,numba as nb
@nb.njit(cache=True)
def inunda(z):
    n,m=z.shape; N=n*m; f=z.ravel().copy(); par=np.full(N,-1,np.int32); vis=np.zeros(N,np.uint8); orden=np.empty(N,np.int32); k=0
    hv=np.empty(N//2+10,np.float32); hi=np.empty(N//2+10,np.int32); s=0
    def _():pass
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
def cama(par,orden,A,z,umbral):
    """altura del cauce: nunca mas alta que aguas arriba (los arboles sobre el rio la inflan)"""
    r=z.copy()
    for t in range(orden.size-1,-1,-1):
        c=orden[t]; p=par[c]
        if p>=0 and A[c]>=umbral and r[c]<r[p]: r[p]=r[c]
    return r
@nb.njit(cache=True)
def hand8(par,orden,A,z,r,umbral):
    """decimas de metro sobre el rio (0-254; 255 = mas o sin rio)"""
    H=np.full(par.size,255,np.uint8); q=np.full(par.size,-1,np.int32)
    for t in range(orden.size):
        c=orden[t]
        if A[c]>=umbral: q[c]=c
        elif par[c]>=0: q[c]=q[par[c]]
        if q[c]>=0:
            h=(z[c]-r[q[c]])*10
            H[c]=0 if h<0 else (254 if h>254 else np.uint8(h))
    return H
