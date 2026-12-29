# Junta por canton todo lo que el visor muestra: agua filtrada, anos, subida del rio, vias, parroquias, manzanas
import pickle,json,numpy as np,zlib,gzip,base64,time,collections,pyproj,pandas as pd,sys
from shapely.geometry import LineString
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; O=pickle.load(open('datos/canton.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb')); PT=pickle.load(open('datos/puntos.pkl','rb')); CN=json.load(open('../datos/cantones.json',encoding='utf8')); U=pd.read_pickle('../datos/unidades2.pkl'); RF=pd.read_pickle('../datos/refs.pkl'); t0=time.time()
cp=np.array([0]+[int(p['c']) for p in P]+[0]*86); DISCO=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a*a+b*b)*900<=62*62]; NIV=np.arange(.5,8.01,.5)
par={k:np.load(f'datos/par_{k}.npy',mmap_mode='r')[:].ravel() for k in G}; H5={k:np.load(f'datos/f5_{k}.npy',mmap_mode='r')[:].ravel() for k in G}; Zf={k:np.load(f'datos/zf_{k}.npy',mmap_mode='r')[:].ravel() for k in G}; MG={k:np.load(f'datos/mag_{k}.npy',mmap_mode='r')[:].ravel() for k in G}; SO=np.load('datos/soc2_esm.npy').ravel()
# vias en puntos cada 30 m
T=pyproj.Transformer.from_crs(4326,32717,always_xy=True); V=[]
for e in json.load(open('datos/vias.json')):
    t=e['tags']; h=t['highway'].replace('_link',''); k={'motorway':0,'trunk':0,'primary':0,'secondary':1}.get(h,2); g=np.array([(p['lon'],p['lat']) for p in e['geometry']]); x,y=T.transform(g[:,0],g[:,1]); V.append((k,LineString(np.c_[x,y-1e7]),t.get('ref','') or '',t.get('name','') or '',t.get('bridge','no')!='no'))
vp=[];vi=[]
for i,(k,l,_,_,pu) in enumerate(V):
    s=np.arange(15,l.length,30); q=np.array([l.interpolate(d).coords[0] for d in s]) if len(s) else np.zeros((0,2)); vp.append(q); vi.append(np.full(len(q),i))
vp=np.concatenate(vp); vi=np.concatenate(vi); R={}
for C in CN:
    c=C['c']; ci=int(c); q=O[c]; k=q['k']; x0,y1,W,H=G[k]; n=q['n']; px=q['px']; un=lambda z:np.unpackbits(z,count=n).astype(bool); h=H5[k][px].astype(int); z=Zf[k][px]; bien=(h<=50)&(z>=12)&~un(q['hab']); ve=un(q['ve'])&~un(q['hab']); e=PT[k]; m=cp[par[k][e['px']]]==ci; bp=e['px'][m]; bg=e['p'][m]; bu=e['u'][m]; bpa=par[k][bp]
    zs=np.zeros(W*H,'uint8'); zs[px]=q['cl']+1; bz=zs[bp]; bh=H5[k][bp].astype(int); D=[]; F={}; wd=collections.Counter(); anio=collections.defaultdict(lambda:[np.zeros(n,'uint8'),0]); ymax={}; pmax=None
    for d in q['D']:
        if d[3]<.9: continue
        f=un(q['F'][(d[0],d[1])])&bien; w=px[f]; pe=ca=0; zc=None
        if len(w): E=np.unique((w[:,None]+np.array([r*W+cc for r,cc in DISCO])[None]).ravel()); zc=np.isin(bp,E); pe=float(bg[zc].sum()); ca=int(zc.sum())
        km=float(f.sum()*9e-4); L=(d[0],d[1],d[2],round(km,2),round(pe),ca); D.append(L); F[(d[0],d[1])]=np.packbits(f)
        if d[0]>='2026-09' and zc is not None:
            for a in np.unique(bu[zc]): wd[int(a)]+=1
        y=int(d[0][:4])
        if d[0][5:7]<='05': a=anio[y]; a[0]+=f.astype('uint8'); a[1]+=1
        if d[0][5:7]<='05' or d[0]>='2026-09':
            yk='nino' if d[0]>='2026-09' else y
            if yk not in ymax or km>ymax[yk][0][3]: ymax[yk]=(L,F[(d[0],d[1])])
    an=np.zeros(n,'uint8'); ny=0
    for y,(a,nn) in anio.items():
        if nn>=5: an+=(a>=2); ny+=1
    # subida del rio
    vk=cp[np.r_[par[k]][np.clip(((y1-1e7-vp[:,1])/30).astype(int),0,H-1)*W+np.clip(((vp[:,0]-x0)/30).astype(int),0,W-1)]]==ci; vk&=(vp[:,0]>x0)&(vp[:,0]<x0+30*W)&(vp[:,1]+1e7<y1)&(vp[:,1]+1e7>y1-30*H); vpx=(((y1-1e7-vp[vk,1])/30).astype(int)*W+((vp[vk,0]-x0)/30).astype(int)); vz=zs[vpx]>0; vh=H5[k][vpx].astype(int); r=RF[(RF.x>x0)&(RF.x<x0+30*W)&(RF.y<y1)&(RF.y>y1-30*H)]; rp=((y1-r.y.values)/30).astype(int)*W+((r.x.values-x0)/30).astype(int); r=r[cp[par[k][rp]]==ci]; rp=((y1-r.y.values)/30).astype(int)*W+((r.x.values-x0)/30).astype(int); rz=zs[rp]>0; rh=H5[k][rp].astype(int); ed=(r.tipo=='EDIFICIO EDUCACIONAL').values; sa=(r.tipo=='ESTABLECIMIENTO DE SALUD').values
    S=[]
    for lv in NIV:
        i=(bz>0)&(bh<=lv*10); j=rz&(rh<=lv*10); S.append([round(float(bg[i].sum())),int(i.sum()),int((j&ed).sum()),int((j&sa).sum()),round(float((vz&(vh<=lv*10)).sum()*.03),1),round(float((h<=lv*10).sum()*9e-4),1)])
    # parroquias
    ds=[d for d in D if d[0]>='2026-09']; mx=max(ds,key=lambda d:d[3]) if ds else None; ul=ds[-1] if ds else None; PA=[]
    for p in P:
        if p['c']!=c: continue
        i=bpa==p['i']+1; qp=q['par']==p['i']+1; g=lambda s:round(float(bg[i&s].sum())); kmx=[round(float((un(F[(o[0],o[1])])&qp).sum()*9e-4),2) if o else 0 for o in(mx,ul)]
        PA.append(dict(i=p['i'],n=p['n'],u=p['u'],pob=g(np.ones(len(bp),bool)),of=[g(bz==4+1),g(bz==3+1),g(bz==2+1),g(bz==1)],r=[g((bz>0)&(bh<=v*10)) for v in NIV],km=kmx,ve=round(float((ve&qp&(q['cl']>=2)).sum()/max(1,(qp&(q['cl']>=2)&~un(q['hab'])).sum())),3),zo=[round(float((qp&(q['cl']==v)).sum()*9e-4),1) for v in(4,3,2)]))
    so=None
    if k=='esm':
        s=np.where((SO==1)&(cp[par[k]]==ci))[0];
        if len(s)*9e-4>=.1: E=np.unique((s[:,None]+np.array([a*W+b for a in range(-3,4) for b in range(-3,4) if (a*a+b*b)*900<=100*100])[None]).ravel()); zc=np.isin(bp,E); so=dict(px=s,km=round(len(s)*9e-4,2),pe=round(float(bg[zc].sum())),ca=int(zc.sum()),un={int(a):int((bu[zc]==a).sum()) for a in np.unique(bu[zc])})
    sus=(q['cl']>=2)&~un(q['hab']); R[c]=dict(k=k,n=n,px=px,cl=q['cl'],h=h.astype('uint8'),ve=q['ve'],hab=q['hab'],D=D,F=F,an=an,ny=ny,ymax=ymax,S=S,PA=PA,so=so,wd=dict(wd),vep=round(float((ve&sus).sum()/max(1,sus.sum())),3),mx=mx,ul=ul,pub=[(int(a.x),int(a.y-1e7),int(e_),a.nom,round(hh/10,1),int(zz)) for a,e_,hh,zz in zip(r.itertuples(),np.where(ed,1,np.where(sa,2,0)),rh,rz) if e_>0],hu={int(a):(float(np.median(bh[bu==a])),float(bg[(bu==a)&(bz>=3)].sum()/max(1e-6,bg[bu==a].sum())),float(bg[(bu==a)&(bz==1)].sum()/max(1e-6,bg[bu==a].sum()))) for a in np.unique(bu)})
    print(c,C['n'][:12].ljust(12),'ve %.0f%%'%(100*R[c]['vep']),'max',mx and (mx[0],mx[3],mx[4]),'ult',ul and (ul[0],ul[3]),'anios',ny,'con agua>=2 anos km2 %.1f'%((an>=2).sum()*9e-4),'| sube 1/2/3/5 m personas',[S[i][0] for i in(1,3,5,9)],'escuelas 3 m',S[5][2],'vias km',S[5][4],'%.0f s'%(time.time()-t0),flush=True)
pickle.dump((R,V),open('datos/junta.pkl','wb'))
