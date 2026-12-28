# Empaca los datos por canton: JSON -> gzip -> base64
import pandas as pd,numpy as np,json,gzip,base64,pickle,re,time
from pyproj import Transformer
from rutas import BASE as W,DATOS as D,AQUI; t0=time.time()
exec(re.search(r"^CAN=.*$",open(AQUI+'armar.py',encoding='utf8').read(),re.M).group(0))
TI=Transformer.from_crs(32717,4326,always_xy=True)
g=pd.read_pickle(D+'unidades2.pkl'); E=pd.read_pickle(D+'encuentro.pkl'); R=pd.read_pickle(D+'refs.pkl'); O=pd.read_pickle(D+'osm.pkl').reset_index(drop=True); O0=json.load(open(D+'osm_esmeraldas.json',encoding='utf8'))+json.load(open(D+'osm_manabi.json',encoding='utf8'))
# 'ob' apunta a la tabla O filtrada en el mismo orden
F,can=pickle.load(open(D+'lineas.pkl','rb')); PO={**pickle.load(open(D+'poli_08.pkl','rb')),**pickle.load(open(D+'poli_13.pkl','rb'))}
cen=pd.read_pickle(D+'centros.pkl'); I=lambda v:[int(x) for x in np.nan_to_num(np.asarray(v,float),nan=-1,posinf=-1).round(0)]
out={}; tam=0
for c,n in CAN.items():
    q=g[g.c==c].copy(); q=q[(q.pers>0)|(q.nv>0)]; q['o3']=np.where(q.nv==3,q.e_pers,q.pt); q=q.sort_values(['nv','o3'],ascending=False); x0,y0=int(q.x.min()-2000),int(q.y.min()-2000)
    fr=np.where(q.nv>0,q.fr,0); refs={};
    def rid(tab,i,pre):
        if i<0: return -1
        k=(pre,int(i));
        if k not in refs: refs[k]=len(refs)
        return refs[k]
    # referencia: la mas cercana entre edificio con nombre y barrio OSM; se guardan ambas
    rf=[rid(R,i,'r') for i in q.rf]; ob=[rid(O,i,'o') for i in q.ob]; ep=[rid(E,i,'e') for i in q.ep]
    ref=[];
    for (p,i) in refs:
        r=(R if p=='r' else O if p=='o' else E).loc[i]; ref.append([r.nom if p!='o' else r.n,int(r.x-x0),int(r.y-y0),{'r':0,'o':1}.get(p,2+int(r.tp) if p=='e' else 0)])
    pol=[]
    for k in q.index:
        v=PO.get(k) if q.urb[k] else None
        if not v: pol.append(0); continue
        a=max(v,key=len); a=a-np.array([x0,y0]); d=np.vstack([a[:1],np.diff(a,axis=0)]); pol.append(d.astype(int).ravel().tolist())
    ln=[[int(k)]+np.vstack([(a-np.array([x0,y0]))[:1],np.diff(a,axis=0)]).astype(int).ravel().tolist() for (k,a),cc in zip(F,can) if cc==c]
    lab=[[r.n,int(r.x-x0),int(r.y-y0),{'city':0,'town':0,'suburb':1,'quarter':1,'neighbourhood':1,'village':1,'residential':2,'hamlet':2,'locality':3}.get(r.t,3)] for r in O[O.c==c].itertuples()]
    J=dict(c=c,n=n,x0=x0,y0=y0,lat=round(float(cen.lat[c]),3),lon=round(float(cen.lon[c]),3),pob=int(g[g.c==c].pers.sum()),
        id=list(q.index),u=I(q.urb),px=I(q.px-x0),py=I(q.py-y0),nv=I(q.nv),nl=I(q.nl),nq=I(q.nq),nr=I(q.nr),
        H=I(q.H.where(q.nl>0)),ag=I(q.ang.where(q.nl>0)),am=[round(float(v),1) for v in np.nan_to_num(q.am.where(q.nq>0),nan=-1,posinf=-1)],dm=I(q.dm.where(q.nq>0)),
        cas=I(q.cas),ed=I(q.n),fr=I(100*fr),p=I(q.pers),k5=I(q.n5),m65=I(q.m65),an=I(q.anda),hg=I(q.hog),
        sa=I(100*q.sinauto/q.hog.clip(lower=1)),de=I(100*q.debil/q.pared.clip(lower=1)),
        rf=rf,rd=I(q.rd),ob=ob,od=I(q.od),ep=ep,ex=I(q.ex),dep=I(q['ed']),ref=ref,pol=pol,ln=ln,lab=lab)
    s=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode(); z=base64.b64encode(gzip.compress(s,9)).decode(); out[c]=z; tam+=len(z)
json.dump(out,open(D+'paquete.json','w')); print('cantones',len(out),'| MB en total',round(tam/1e6,2),'|',{CAN[c]:round(len(z)/1000) for c,z in out.items()},round(time.time()-t0,1),'s')
