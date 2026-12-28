# Que quebrada limpiar primero: tramos entre confluencias con mas gente pegada al cauce
import pickle,numpy as np,pandas as pd,re,time
from scipy.spatial import cKDTree
from pyproj import Transformer
from rutas import DATOS as D,AQUI; t0=time.time(); TI=Transformer.from_crs(32717,4326,always_xy=True)
exec(re.search(r"^CAN=.*$",open(AQUI+'armar.py',encoding='utf8').read(),re.M).group(0))
b=pd.read_pickle(D+'edif_final.pkl')[['x','y','k','dm','hm','am']]; g=pd.read_pickle(D+'unidades2.pkl'); b['pp']=(g.pers/g.n.clip(lower=1)).reindex(b.k).values; b['p5']=(g.n5/g.n.clip(lower=1)).reindex(b.k).values
b=b[(b.dm<=70)&(b.hm<=3)&(b.am<=80)&b.pp.notna()]
Ls=pickle.load(open(D+'cauces_l.pkl','rb')); YR=[(9995010,10103000),(10103000,10166010),(9913000,10020000),(9800010,9913000)]; S=[]
for (ij,a,m),(y0,y1) in zip(Ls,YR):
    x=m[0]+ij[:,1]*30+15; y=m[1]-ij[:,0]*30-15; k=(a>=1.5)&(a<=80)&(y>=y0-500)&(y<y1+500); ij,a,x,y=ij[k],a[k],x[k],y[k]
    n,mm=ij.max(0)+2; ix=np.full((n+1,mm+1),-1,np.int32); ix[ij[:,0],ij[:,1]]=np.arange(len(a)); best=np.full(len(a),-1); ba=np.full(len(a),np.inf)
    for dr in(-1,0,1):
        for dc in(-1,0,1):
            if dr==0 and dc==0: continue
            q=ix[np.clip(ij[:,0]+dr,0,n),np.clip(ij[:,1]+dc,0,mm)]; aq=np.where(q>=0,a[q],np.inf); v=(q>=0)&(aq>a)&(aq<ba); best[v]=q[v]; ba[v]=aq[v]
    nh=np.bincount(best[best>=0],minlength=len(a)); seg=np.full(len(a),-1); ns=0; o=np.argsort(a)
    # tramo nuevo donde nace un cauce o donde se juntan dos
    for i in o:
        if seg[i]<0: seg[i]=ns; ns+=1
        j=best[i]
        if j>=0 and nh[j]==1: seg[j]=seg[i]
    q=b[(b.y>=y0)&(b.y<y1)]; d,i=cKDTree(np.c_[x,y]).query(np.c_[q.x,q.y]); ok=d<=110; q=q[ok]; i=i[ok]
    # parte cada tramo en pedazos de ~900 m para que sirva de orden de trabajo
    pos=np.zeros(len(a),int);
    for s_i in o:
        j=best[s_i]
        if j>=0 and seg[j]==seg[s_i]: pos[j]=pos[s_i]+1
    sg=seg*1000+pos//28; T=pd.DataFrame(dict(s=sg[i],pp=q.pp.values,p5=q.p5.values,k=q.k.values,c=i));
    G=T.groupby('s').agg(p=('pp','sum'),p5=('p5','sum'),cas=('pp','size'),c0=('c','min'),k=('k',lambda v:v.mode()[0]))
    for s_,r in G[G.p>=25].iterrows():
        cc=np.where(sg==s_)[0]; cc=cc[np.argsort(a[cc])]; L=np.hypot(np.diff(x[cc]),np.diff(y[cc])); L=L[L<60].sum(); us=np.unique(T.c[T.s==s_]); xm,ym=np.average(x[us]),np.average(y[us]); w=np.argmin(np.hypot(x[cc]-xm,y[cc]-ym))
        S.append(dict(c=r.k[:4],p=r.p,p5=r.p5,cas=r.cas,L=L,a=a[cc].max(),x=x[cc][w],y=y[cc][w],xa=x[cc[0]],ya=y[cc[0]],xb=x[cc[-1]],yb=y[cc[-1]],pts=np.c_[x[cc],y[cc]].round().astype(int)))
    print(len(S),round(time.time()-t0,1),'s',flush=True)
S=pd.DataFrame(S); S=S[S.c.isin(CAN)]; O=pd.read_pickle(D+'osm.pkl').reset_index(drop=True); R=pd.read_pickle(D+'refs.pkl')
d,i=cKDTree(np.c_[O.x,O.y]).query(np.c_[S.x,S.y]); S['ob'],S['od']=O.n.values[i],d.round(); d,i=cKDTree(np.c_[R.x,R.y]).query(np.c_[S.x,S.y]); S['rf'],S['rd']=R.nom.values[i],d.round(); S['lon'],S['lat']=TI.transform(S.x.values,S.y.values)
S=S.sort_values(['c','p'],ascending=[True,False]).reset_index(drop=True); S.to_pickle(D+'limpiar.pkl')
for c in('1322','0801','0806','1301','1314'):
    print('==',CAN[c],len(S[S.c==c]),'tramos'); print(S[S.c==c][['p','p5','cas','L','a','lat','lon','ob','od','rf','rd']].head(8).round({'p':0,'p5':0,'L':0,'a':1,'lat':4,'lon':4}).to_string())
print(S.groupby('c').agg(n=('p','size'),p=('p','sum'),km=('L',lambda v:v.sum()/1000)).round(0).astype(int).T.to_string())
