# Un archivo por canton para el visor: cabecera JSON + capas binarias, todo en gzip
import pickle,json,numpy as np,gzip,base64,struct,time,sys,os,pandas as pd,zlib,datetime as dt
from shapely.geometry import LineString,box
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; (R,V)=pickle.load(open('datos/junta.pkl','rb')); CN=json.load(open('../datos/cantones.json',encoding='utf8')); PQ=json.load(open('../datos/paquete2.json')); U=pd.read_pickle('../datos/unidades2.pkl'); REP=json.load(open('datos/reportes.json',encoding='utf8')); P=pickle.load(open('datos/parroquias.pkl','rb')); PT=pickle.load(open('datos/puntos.pkl','rb')); O=pickle.load(open('datos/canton.pkl','rb')); t0=time.time()
def va(a):                                                    # enteros no negativos en base 128
    a=np.asarray(a,'int64'); o=bytearray()
    for v in a.tolist():
        while v>127: o.append(v&127|128); v>>=7
        o.append(v)
    return bytes(o)
import re,unicodedata
def pal(t): t=''.join(q for q in unicodedata.normalize('NFD',t.lower()) if unicodedata.category(q)!='Mn'); return {w for w in re.findall(r'[a-z0-9]+',t) if w not in('barrio','barrios','sector','sectores','recinto','recintos','el','la','los','las','de','del','y','comunidad','comunidades','ciudadela','via','cdla')}
def unicos(L):
    S=[]
    for r in sorted(L,key=lambda r:r['rep'],reverse=True):
        a=pal(r['sector']); rep=False
        for z in S:
            if z['que']==r['que'] and z['cuando'][:10]==r['cuando'][:10]:
                b=pal(z['sector']); m=min(len(a),len(b))
                if m and len(a&b)/m>=.6: rep=True; break
        if not rep: S.append(r)
    return sorted(S,key=lambda r:r['cuando'],reverse=True)
def corta(t):
    t=re.sub(r'\s+',' ',t).strip()
    if len(t)<=300: return t
    i=max(t.rfind('. ',0,300),t.rfind('; ',0,300)); return t[:i+1] if i>120 else t[:297].rsplit(' ',1)[0]+'…'
def difs(ix): ix=np.asarray(ix,'int64'); return va(np.diff(ix,prepend=0)) if len(ix) else b''
par={k:np.load(f'datos/par_{k}.npy',mmap_mode='r') for k in G}; pid={p['i']:p for p in P}; TAM={}; ix=U.index.values.astype(str); pos={v:i for i,v in enumerate(ix)}
for C in CN:
    c=C['c']; q=R[c]; k=q['k']; x0,y1,W,H=G[k]; n=q['n']; D0=json.loads(gzip.decompress(base64.b64decode(PQ[c]))); ci=[p['i']+1 for p in P if p['c']==c]
    m=np.isin(par[k][:],ci); f=np.where(m.any(1))[0]; g=np.where(m.any(0))[0]; r0,r1,c0,c1=f[0],f[-1]+1,g[0],g[-1]+1; w,h=int(c1-c0),int(r1-r0); fl=(q['px']//W-r0)*w+(q['px']%W-c0); B={}; un=lambda z:np.unpackbits(z,count=n).astype(bool)
    s=np.where(np.diff(fl,prepend=-9)!=1)[0]; e=np.r_[s[1:],n]; run=e-s; gap=fl[s]-np.r_[0,(fl[s]+run)[:-1]]; B['zr']=va(np.stack([gap,run],1).ravel()); B['cl']=q['cl'].astype('uint8').tobytes(); B['h']=np.clip(np.ceil(q['h']/5),1,17).astype('uint8').tobytes(); vis=un(q['ve'])&~un(q['hab']); B['ve']=np.packbits(vis).tobytes()
    z=O[c]['par']; ui=sorted(set(z.tolist())); B['pa']=np.searchsorted(ui,z).astype('uint8').tobytes()
    if q['ny']: B['an']=q['an'].astype('uint8').tobytes()
    DD=[d for d in q['D'] if d[0]>='2026-01-01']; F=[difs(np.where(un(q['F'][(d[0],d[1])]))[0]) for d in DD]; B['ag']=b''.join(F); al=[len(x) for x in F]
    # anos: el dia con mas agua de cada uno
    Y=[(str(y),v[0],difs(np.where(un(v[1]))[0])) for y,v in sorted(q['ymax'].items(),key=lambda t:str(t[0])) if q['ny'] or y=='nino']; B['ym']=b''.join(y[2] for y in Y)
    ban=None
    if q['ny']:                                               # lo visto de 2015 a 2025, de enero a mayo
        A=[(int(d[0][:4]),dt.date(2026,int(d[0][5:7]),min(28,int(d[0][8:]))).timetuple().tm_yday,d[3]) for d in q['D'] if d[0]<'2026' and d[0][5:7]<='05']; ban=[]
        for x in range(5,152,8):
            v=np.array([a[2] for a in A if abs(a[1]-x)<=12]);
            if len(v)>=12: ban.append([x]+[round(float(t),2) for t in np.percentile(v,[10,50,90])])
    seco=[d[3] for d in q['D'] if '2026-06'<=d[0]<'2026-10']; so=None
    if q['so']: s0=q['so']; B['so']=difs(np.sort((s0['px']//W-r0)*w+(s0['px']%W-c0))); so=dict(km=s0['km'],pe=s0['pe'],ca=s0['ca'])
    # manzanas: lo del tablero que hace falta, mas hogares, y lo nuevo
    I=[pos[i] for i in D0['id']]; u=U.iloc[I]; hg=np.array(D0['hg']); poco=(hg<3); lim=lambda a:np.where(poco,-1,np.round(np.nan_to_num(np.asarray(a,float)))).astype(int).tolist(); hu=q['hu']; wd=q['wd']; un_=q['so']['un'] if q['so'] else {}
    b={x:D0[x] for x in('id','u','px','py','nv','nl','nq','nr','H','ag','am','dm','p','hg','rf','rd','ob')}; b.update(k5=lim(D0['k5']),m65=lim(D0['m65']),an=lim(D0['an']),sa=lim(u.sinauto),sc=lim(u.sincel),de=lim(u.debil),vv=lim(u.pared),hr=[int(round(hu[i][0])) if i in hu else 255 for i in I],zo=[255 if i in hu and hu[i][2]>=.5 else int(round(100*hu[i][1])) if i in hu else 0 for i in I],ag2=[int(wd.get(i,0)) for i in I],es=[int(un_.get(i,0)) for i in I])
    X0=x0+int(c0)*30; Y1=y1-int(r0)*30; bx=box(X0-3000,Y1-1e7-h*30-3000,X0+w*30+3000,Y1-1e7+3000); vv=[]
    for kk,l,ref,nom,pu in V:
        if not l.intersects(bx): continue
        a=np.round(np.array(l.simplify(14).coords)).astype(int); a[:,0]-=D0['x0']; a[:,1]-=D0['y0']-10000000; vv.append([kk,ref]+np.diff(a,axis=0,prepend=0).ravel().tolist())
    rp=[dict(q=e['que'],d=e['cuando'][:10],s=e['sector'],t=corta(e['texto']),i=e['imp'],p=pid[e['p']]['n'] if e.get('p') is not None and e['p']>=0 and e['p'] in pid else e['parroquia'],r=e['rep'][:10],x=[[a[0],int(a[1]-D0['x0']),int(a[2]+1e7-D0['y0']),a[3]] for a in e['sit']]) for e in unicos([e for e in REP if e['c']==c])]
    J=dict(c=c,n=C['n'],pr=C['pr'],x0=D0['x0'],y0=D0['y0'],lat=D0['lat'],lon=D0['lon'],pob=D0['pob'],g=[X0-D0['x0'],Y1-D0['y0'],w,h],nz=n,pz=[pid[i-1]['n'] if i else '' for i in ui],D=[list(d) for d in DD],al=al,Y=[[y,list(v),len(t)] for y,v,t in Y],ny=q['ny'],ban=ban,seco=round(float(np.median(seco)),2) if seco else 0,vep=q['vep'],S=q['S'],PA=[{a:v for a,v in p.items()} for p in q['PA']],so=so,tot=dict(p=int(sum(D0['p'])),hg=int(hg.sum()),k5=int(sum(D0['k5'])),m65=int(sum(D0['m65'])),an=int(sum(D0['an'])),sa=int(np.nan_to_num(u.sinauto).sum()),sc=int(np.nan_to_num(u.sincel).sum()),de=int(np.nan_to_num(u.debil).sum()),vv=int(np.nan_to_num(u.pared).sum())),b=b,pol=D0['pol'],ln=D0['ln'],ref=D0['ref'],lab=D0['lab'],vi=vv,rp=rp,pub=[[int(a[0]-D0['x0']),int(a[1]+1e7-D0['y0']),a[2],a[3],float(a[4]),a[5]] for a in q['pub']])
    of=0; T={}; bb=b''
    for a,v in B.items(): T[a]=[of,len(v)]; of+=len(v); bb+=v
    J['bin']=T; j=json.dumps(J,ensure_ascii=False,separators=(',',':'),default=lambda o:o.item()).encode('utf8'); z=gzip.compress(struct.pack('<I',len(j))+j+bb,9,mtime=0); open(f'pag/datos/{c}.gz','wb').write(z); TAM[c]=len(z)
    print(c,C['n'][:12].ljust(12),f'{w}x{h}','zona',n,'fechas',len(DD),'anios',len(Y),'JSON %.0f KB'%(len(j)/1e3),'| gz %.0f KB'%(len(z)/1e3),{a:round(len(zlib.compress(v,9))/1e3) for a,v in B.items()},'poco',int(poco.sum()),'/',len(hg),'%.0f s'%(time.time()-t0),flush=True)
# comun: limites, cantones, conteo oficial de eventos y lo de las dos provincias
T=pd.read_pickle('datos/sngr_tablas.pkl'); EV={}
for p,nn in(('08',7),('13',22)):
    t=T[(T.prov==p)&(T.tot==T.dice)&(T.n==nn)].sort_values('hasta'); t=t[t.tot>=t.tot.cummax()].drop_duplicates('hasta',keep='last'); t['d']=t.hasta.str[:10]; t=t.drop_duplicates('d',keep='last')
    for c in [x for x in T.columns if x.startswith(p) and len(x)==4]: EV[c]=[[a,int(b)] for a,b in zip(t.d,t[c].fillna(0))]
    print(p,'informes completos',len(t),t.d.iloc[0],t.d.iloc[-1],int(t.tot.iloc[-1]))
R0=dict(lim=json.loads(gzip.decompress(base64.b64decode(json.loads(open('../datos/limites.json').read())))),can=[dict(c=C['c'],n=C['n'],pr=C['pr'],pob=C['pob'],z=[[z[2],z[3],z[4],z[5]] for z in sorted(C['z'],key=lambda z:-z[4])[:3]],ve=R[C['c']]['vep'],r3=R[C['c']]['S'][5][0],mx=R[C['c']]['mx'],ul=R[C['c']]['ul']) for C in CN],ev=EV,som=json.load(open('pag/som/som.json')))
z=gzip.compress(json.dumps(R0,ensure_ascii=False,separators=(',',':'),default=lambda o:o.item()).encode('utf8'),9,mtime=0); open('pag/datos/comun.gz','wb').write(z); print('comun KB',len(z)//1000)
print('total MB %.2f'%(sum(TAM.values())/1e6))
