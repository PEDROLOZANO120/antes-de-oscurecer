# Zonas de lluvia, sectores previos, quebradas a limpiar -> se agrega al paquete por canton
import pandas as pd,numpy as np,json,gzip,base64,re,time
from scipy.spatial import cKDTree
from pyproj import Transformer
from previos import PRE,FALTA,FFAL,ALB
from rutas import DATOS as D,AQUI; t0=time.time(); exec(re.search(r"^CAN=.*$",open(AQUI+'armar.py',encoding='utf8').read(),re.M).group(0))
T=Transformer.from_crs(4326,32717,always_xy=True); TI=Transformer.from_crs(32717,4326,always_xy=True)
g=pd.read_pickle(D+'unidades2.pkl'); O=pd.read_pickle(D+'osm.pkl').reset_index(drop=True); L=pd.read_pickle(D+'limpiar.pkl'); P=json.load(open(D+'paquete.json')); CA=[]; out={}
lo,la=TI.transform(g.px.values,g.py.values); g['row']=((1.5-la)/.1).astype(int); g['col']=((lo+81.2)/.1).astype(int); g['mar']=np.where(g.nv>=2,g.e_pers,0); B=pd.read_pickle(D+'edif_final.pkl')[['x','y','k']]
PL=O[O.t.isin(['city','town','village','suburb','quarter'])].reset_index(drop=True); usados=set()
for c,n in CAN.items():
    J=json.loads(gzip.decompress(base64.b64decode(P[c]))); q=g[g.c==c]; z=q.groupby(['row','col']).apply(lambda v:pd.Series(dict(m=v.mar.sum(),x=np.average(v.px,weights=v.mar+1e-6),y=np.average(v.py,weights=v.mar+1e-6))),include_groups=False).sort_values('m',ascending=False)
    z['ac']=z.m.cumsum()/z.m.sum(); k=max(1,int((z.ac.shift(fill_value=0)<.85).sum())); z=z.head(min(k,8)).reset_index(); pc=PL[PL.c==c]
    Z=[]; usa_z=set(); oc=O[O.c==c]; oc=oc if len(oc) else O
    for r in z.itertuples():
        w=pc if len(pc) else PL; d=np.hypot(w.x-r.x,w.y-r.y)-np.where(w.t.isin(['city','town']),1500,0); nom=w.n.iloc[int(np.argmin(d))]
        if nom in usa_z:
            for j in np.argsort(np.hypot(oc.x-r.x,oc.y-r.y).values)[:40]:
                if oc.n.iloc[j] not in usa_z and oc.t.iloc[j]!='residential': nom=oc.n.iloc[j]; break
        usa_z.add(nom); X,Y=TI.transform(r.x,r.y); Z.append([int(r.row),int(r.col),round(Y,3),round(X,3),int(r.m),nom,int(r.x-J['x0']),int(r.y-J['y0'])])
    idx={k:i for i,k in enumerate(J['id'])}; nv=np.array(J['nv']); pp=np.array(J['p']); ur=np.array(J['u']); mejor=np.full(len(nv),-1); ms=np.zeros(len(nv)); pr=[p for p in PRE if p[0]==c]; nota={}
    for j,p in enumerate(pr):
        a,b_=T.transform(p[3],p[2]); h=B[(np.abs(B.x-a)<=p[4])&(np.abs(B.y-b_)<=p[4])]; h=h[np.hypot(h.x-a,h.y-b_)<=p[4]].groupby('k').size(); h=h[[k in idx for k in h.index]]; ii=np.array([idx[k] for k in h.index],int); sh=h.values/g.n.reindex(h.index).values
        ok=(pp[ii]>0)&(sh>=np.where(ur[ii]==1,.4,.25))&((nv[ii]>=1)|(p[5] in('inundación','riesgo')))
        if not ok.any() and len(ii):
            w=(pp[ii]>0)*h.values; ok=np.zeros(len(ii),bool); ok[int(np.argmax(w))]=True; nota[j]=1
        for i,sv in zip(ii[ok],sh[ok]):
            if sv>ms[i]: mejor[i]=j; ms[i]=sv
    S=[]
    for j,p in enumerate(pr):
        ii=np.where(mejor==j)[0]; a,b=T.transform(p[3],p[2]); S.append(dict(n=p[1],t=p[5],mv=p[6],of=int('obligatoria del COE' in p[7]),q=p[7],s=p[8],i=ii.tolist(),x=int(a-J['x0']),y=int(b-J['y0']),r=p[4],g=nota.get(j,0))); print(f"{n:12s} {p[1]:28s} manzanas {len(ii):3d} personas {int(np.array(J['p'])[ii].sum()):5d}  niveles {np.bincount(nv[ii],minlength=4).tolist()} rural {int((np.array(J['u'])[ii]==0).sum())} {'LOCALIDAD ENTERA' if j in nota else ''}")
    l=L[L.c==c].head(20); Q=[[int(r.x-J['x0']),int(r.y-J['y0']),round(r.p),round(r.p5),int(r.cas),round(r.L),round(r.a,1),r.ob,int(r.od),r.rf,int(r.rd),(r.pts-np.array([J['x0'],J['y0']]))[::3].ravel().tolist()] for r in l.itertuples()]
    J.update(z=Z,pre=[q_ for q_ in S if pp[q_['i']].sum()],falta=FALTA.get(c,[])+[q_['n'] for q_ in S if not pp[q_['i']].sum()],ffal=FFAL.get(c,''),fof=int(c=='0801'),alb=[list(a) for a in ALB.get(c,[])],qb=Q); s=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode(); out[c]=base64.b64encode(gzip.compress(s,9)).decode()
    CA.append(dict(c=c,n=n,pr='Esmeraldas' if c[:2]=='08' else 'Manabí',pob=J['pob'],m=[int(sum(p*f/100 for p,f,v in zip(J['p'],J['fr'],J['nv']) if v>=i)) for i in(1,2,3)],z=[a[:6] for a in Z]))
json.dump(out,open(D+'paquete2.json','w')); json.dump(CA,open(D+'cantones.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print('MB',round(sum(map(len,out.values()))/1e6,2),'zonas',sum(len(a['z']) for a in CA),round(time.time()-t0,1),'s')
for a in CA[:9]: print(a['n'],a['pob'],a['m'],[(z[5],z[4]) for z in a['z']])
