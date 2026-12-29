# Limites de provincia, canton y parroquia para el tablero y las laminas.
# Cada linea se guarda una sola vez y sabe que separa: 0 costa, 1 parroquia, 2 canton, 3 provincia, 4 internacional (+10 si es entre vecinos).
# Cantones: CONALI, noviembre de 2024. Parroquias: CONALI/CNE 2022. Sosote, creada despues, sale de los sectores del INEC (2026).
import geopandas as gpd,pandas as pd,numpy as np,shapely,json,gzip,base64,time,re,unicodedata
from shapely.ops import split
from rutas import DATOS as D,MGN,PARROQUIAS,CANTONES,PROVINCIAS
t0=time.time(); OY=9_000_000; PROP={'08':'Esmeraldas','13':'Manabí'}
nz=lambda s:re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFD',s.upper()).encode('ascii','ignore').decode())
MEN={'DE','DEL','LA','LAS','LOS','EL','Y'}
def lindo(s): return ' '.join(w.lower() if i and w in MEN else w.capitalize() for i,w in enumerate(s.split()))
capa=lambda z:'/vsizip/'+z+'/'+z.split('/')[-1].replace('.zip','.shp') if z.endswith('.zip') and 'CONALI' in z else z
# nombre como se escribe; la clave es canton|parroquia, como viene en la capa del CNE
NOM={k:v for a in '''ATACAMES|LA UNION=La Unión;ATACAMES|SUA/BOCANA=Súa;ATACAMES|TONCHIGUE=Tonchigüe;ELOY ALFARO|ATAHUALPA/CAMARONES=Atahualpa;ELOY ALFARO|BORBON=Borbón;ELOY ALFARO|COLON ELOY DE MARIA=Colón Eloy del María
ELOY ALFARO|PAMPANAL DE BOLIVAR=Pampanal de Bolívar;ELOY ALFARO|SAN JOSE DE CAYAPAS=San José de Cayapas;ELOY ALFARO|SANTA LUCIA DE LAS PEÑAS=Santa Lucía de las Peñas;ELOY ALFARO|TELEMBI=Telembí;ELOY ALFARO|TIMBIRE=Timbiré;ELOY ALFARO|VALDEZ/LIMONES/=Valdez (Limones)
ESMERALDAS|CRNL.CARLOS CONCHA TORRES=Crnel. Carlos Concha Torres;ESMERALDAS|BARTOLOME RUIZ=Bartolomé Ruiz;ESMERALDAS|LUIS TELLO / LAS PALMAS /=Luis Tello;ESMERALDAS|SIMON PLATA TORRES=Simón Plata Torres;MUISNE|BOLIVAR=Bolívar;MUISNE|SAN JOSE DE CHAMANGA=San José de Chamanga
QUININDE|CUBE / CHANCAMA=Cube;QUININDE|LA UNION=La Unión;QUININDE|MALIMPIA / GUAYLLABAMBA=Malimpia;QUININDE|ROSA ZARATE=Rosa Zárate;RIO VERDE|CHUMUNDE=Chumundé;RIO VERDE|MONTALVO / HORQUETA=Montalvo;RIO VERDE|RIO VERDE=Rioverde
SAN LORENZO|5 DE JUNIO/HUIMBI=5 de Junio;SAN LORENZO|ALTO TAMBO/GUADAL=Alto Tambo;SAN LORENZO|ANCON/PALMA REAL=Ancón;SAN LORENZO|CALDERON=Calderón;SAN LORENZO|CONCEPCION=Concepción;SAN LORENZO|SAN JAVIER DE CACHABI=San Javier de Cachaví;SAN LORENZO|TULULBI /RICAURTE=Tululbí
24 DE MAYO|ARQ. SIXTO DURAN BALLEN=Arq. Sixto Durán Ballén;CHONE|BOYACA=Boyacá;CHONE|SAN ANTONIO / DEL PELUDO=San Antonio;EL CARMEN|EL PARAISO / LA 14=El Paraíso La 14;EL CARMEN|SANTA MARIA=Santa María;FLAVIO ALFARO|NOVILLO=San Francisco de Novillo;JARAMIJO|JARAMIJO=Jaramijó
JIPIJAPA|DR. MIGUEL MORAN LUCIO=Dr. Miguel Morán Lucio;JIPIJAPA|MANUEL INOCENCIO PARRALES=Manuel Inocencio Parrales y Guale;JIPIJAPA|AMERICA / LA CERA=América;JIPIJAPA|LA UNION=La Unión;JIPIJAPA|PEDRO PABLO GOMEZ=Pedro Pablo Gómez;JUNIN|JUNIN=Junín
MONTECRISTI|ANIBAL SAN ANDRES=Aníbal San Andrés;MONTECRISTI|GENERAL ELOY ALFARO DELGA=General Eloy Alfaro Delgado;OLMEDO|OLMEDO /PUCA=Olmedo;PAJAN|PAJAN=Paján;PAJAN|GUALE / STO. DOMINGO=Guale;PEDERNALES|COJIMIES=Cojimíes;PICHINCHA|PICHINCHA /GERMUD=Pichincha;PICHINCHA|SAN SEBASTIAN=San Sebastián
PORTOVIEJO|ANDRES DE VERA=Andrés de Vera;PORTOVIEJO|COLON=Colón;PORTOVIEJO|PICOAZA=Picoazá;PORTOVIEJO|SIMON BOLIVAR=Simón Bolívar;PORTOVIEJO|ABDON CALDERON=Abdón Calderón;PORTOVIEJO|ALHAJUELA / BAJO GRANDE=Alhajuela;PORTOVIEJO|RIO CHICO=Riochico;PORTOVIEJO|SAN PLACIDO=San Plácido
PUERTO LOPEZ|PUERTO LOPEZ=Puerto López;SANTA ANA|HONORATO VASQUEZ=Honorato Vásquez;SANTA ANA|LA UNION=La Unión;SUCRE|BAHIA DE CARAQUEZ=Bahía de Caráquez;SUCRE|LEONIDAS PLAZA G.=Leonidas Plaza Gutiérrez;SUCRE|CHARAPOTO=Charapotó;TOSAGUA|ANGEL PEDRO GILER=Ángel Pedro Giler'''.replace('\n',';').split(';') for k,v in[a.split('=')]}

# ---------- capas oficiales
P=gpd.read_file(capa(PARROQUIAS),where="CODPRO in ('08','13','23','24','09','12','10','04','17')",engine='pyogrio'); C=gpd.read_file(capa(CANTONES),engine='pyogrio',columns=['DPA_CANTON','DPA_DESCAN','DPA_DESPRO'])
cod={(c[:2],nz(n)):c for c,n in zip(C.DPA_CANTON,C.DPA_DESCAN)}; P['c']=[cod.get((a,nz(b))) for a,b in zip(P.CODPRO,P.CANTON)]
f=P.index[P.c.isna()]; i,j=shapely.STRtree(C.geometry.values).query(P.geometry[f].representative_point().values,predicate='within'); P.loc[f[i],'c']=C.DPA_CANTON.values[j]; assert P.c.notna().all()      # nombres escritos distinto en las dos capas
P['pro']=P.CODPRO.isin(list(PROP)); P=P.reset_index(drop=True); print('parroquias',int(P.pro.sum()),'vecinas',int((~P.pro).sum()),'vertices',int(shapely.get_num_coordinates(P.geometry.values).sum()),round(time.time()-t0,1),'s')
P['nom']=[NOM.get(f'{a}|{b}') or lindo(b) for a,b in zip(P.CANTON,P.PARROQUIA)]; P['urb']=(P.ESTADO=='URBANA').astype(int)
# borde con Colombia: se toma el de 2024
g24=C[C.DPA_CANTON=='0805'].geometry.iloc[0]; I=P.index[P.c=='0805']; U=shapely.unary_union(P.geometry[I].values); mas,menos=shapely.difference(g24,U),shapely.difference(U,g24); par=lambda g,m=1e4:[x for x in shapely.get_parts(g) if x.area>m]
for x in par(menos):
    for i in I: P.at[i,'geometry']=shapely.difference(P.geometry[i],x) if shapely.intersection(P.geometry[i],x).area>1 else P.geometry[i]
for x in par(mas):
    i=max(I,key=lambda i:shapely.intersection(P.geometry[i].boundary,x.buffer(.5)).length); P.at[i,'geometry']=shapely.union(P.geometry[i],x); print('San Lorenzo, ajuste 2024:',P.nom[i],round(x.area/1e6,2),'km2')
# Sosote: la linea del INEC, con sus dos puntas llevadas a un vertice del borde oficial
S=gpd.read_file(MGN,layer='sec_a',where="parroquia='131251'",engine='pyogrio').to_crs(P.crs); so=shapely.unary_union(S.geometry.buffer(0).values); r=P.index[(P.c=='1312')][0]; R=P.geometry[r]; R=max(shapely.get_parts(R),key=lambda x:x.area)
l=shapely.line_merge(shapely.intersection(so.boundary,R.buffer(-60))); l=max(shapely.get_parts(l),key=lambda x:x.length); v=shapely.get_coordinates(R.exterior); xy=shapely.get_coordinates(l); cer=lambda p:v[np.argmin(((v-p)**2).sum(1))]
q=sorted(shapely.get_parts(split(R,shapely.LineString(np.vstack([cer(xy[0]),xy,cer(xy[-1])])))),key=lambda x:-shapely.intersection(x,so).area/x.area); assert len(q)==2
P.at[r,'geometry']=q[1]; P=pd.concat([P,gpd.GeoDataFrame([dict(P.loc[r],geometry=q[0],nom='Sosote',PARROQUIA='SOSOTE',urb=0)],crs=P.crs)],ignore_index=True); print('Sosote',round(q[0].area/1e6,1),'km2; Rocafuerte',round(q[1].area/1e6,1),round(time.time()-t0,1),'s')
P=P.sort_values(['pro','c','urb','nom'],ascending=[False,True,False,True]).reset_index(drop=True); NP=int(P.pro.sum())

# ---------- red: cada tramo entre dos nudos se guarda una vez
A,K=[],[]
for i,g in enumerate(P.geometry):
    for p in shapely.get_parts(g):
        for an in[p.exterior,*p.interiors]:
            if shapely.Polygon(an).area<2e4: continue
            c=shapely.get_coordinates(an); k=(np.round(c[:,0]*100).astype(np.int64)<<28)+np.round((c[:,1]-OY)*100).astype(np.int64); k=k[np.r_[True,k[1:]!=k[:-1]]]; A.append(i); K.append(k)
n=np.array([len(k) for k in K]); todo=np.concatenate(K); V,iv=np.unique(todo,return_inverse=True); ini=np.r_[0,np.cumsum(n)]; es=np.ones(len(todo),bool); es[ini[1:]-1]=False; a=iv[:-1][es[:-1]]; b=iv[1:][es[:-1]]
due=np.repeat(np.array(A),n)[:-1][es[:-1]]; E,ie,cu=np.unique(np.minimum(a,b).astype(np.int64)*len(V)+np.maximum(a,b),return_inverse=True,return_counts=True); o=np.argsort(ie,kind='stable'); pos=np.r_[0,np.cumsum(cu)]
p1=due[o[pos[:-1]]]; p2=np.where(cu>1,due[o[np.minimum(pos[:-1]+1,len(o)-1)]],-1); otro=np.where(p1[ie]==due,p2[ie],p1[ie]); gr=np.bincount(np.r_[E//len(V),E%len(V)],minlength=len(V)); print('vertices',len(V),'aristas',len(E),'de mas de dos',int((cu>2).sum()),round(time.time()-t0,1),'s')
X=(V>>28)/100; Y=(V&((1<<28)-1))/100+OY
T,TR,ANI={}, [], []; f=0      # tramo por su arista menor
for i,k,m in zip(A,K,n):
    s=slice(f,f+m-1); f+=m-1; na=a[s]; no=np.r_[na,b[s][-1]]; ot=otro[s]; e=ie[s]; ce=no[0]==no[-1]; cor=(gr[na]!=2)|(ot!=np.roll(ot,1)); c=np.where(cor)[0]
    if not len(c): c=np.array([int(np.argmin(na))])
    na2=np.roll(na,-c[0]); e2=np.roll(e,-c[0]); ot2=np.roll(ot,-c[0]); c=c-c[0]; ref=[]
    for j,u in enumerate(c):
        w=c[j+1] if j+1<len(c) else len(na2); nodos=np.r_[na2[u:w],na2[w%len(na2)]]; cl=int(e2[u:w].min())
        if cl not in T: T[cl]=len(TR); TR.append([nodos,i,int(ot2[u])]); ref.append(T[cl])
        else: q0=TR[T[cl]][0]; ig=(q0[0]==nodos[0] and q0[1]==nodos[1]); ref.append(T[cl] if ig else ~T[cl])
    ANI.append((i,ref))
print('tramos',len(TR),'anillos',len(ANI),round(time.time()-t0,1),'s')
E=gpd.read_file(capa(PROVINCIAS),engine='pyogrio'); E=E[E.centroid.x>450_000].reset_index(drop=True); tE=shapely.STRtree(E.geometry.values); interior=lambda nod:len(tE.query(shapely.Point(X[nod[len(nod)//2]],Y[nod[len(nod)//2]]),predicate='dwithin',distance=2))>1
# que separa cada tramo; la punta norte de San Lorenzo parte la costa del borde con Colombia
pc=P.c.values; pu=P.urb.values; norte=max(((Y[t[0]].max(),X[t[0]][np.argmax(Y[t[0]])]) for t in TR if t[2]<0 and pc[t[1]]=='0805')); CLA=[]
for nod,i,j in TR:
    if j>=0: k=1 if pc[i]==pc[j] else 2 if pc[i][:2]==pc[j][:2] else 3
    else: k=4 if pc[i] in('0805','0401') and X[nod].mean()>norte[1] and Y[nod].mean()>10_080_000 and not interior(nod) else 3 if i>=NP and interior(nod) else 0
    CLA.append(k+(10 if i>=NP and (j<0 or j>=NP) else 0))
print('punta norte',[round(v) for v in norte[::-1]],'km por clase',{k:round(sum(np.hypot(np.diff(X[t[0]]),np.diff(Y[t[0]])).sum() for t,c in zip(TR,CLA) if c==k)/1e3) for k in sorted(set(CLA))})
# tramo de costa y Colombia a la vez: se parte en la punta norte
def parte():
    for z,(nod,i,j) in enumerate(TR):
        if j<0 and pc[i]=='0805' and abs(Y[nod].max()-norte[0])<.5:
            m=int(np.argmax(Y[nod]));
            if 0<m<len(nod)-1:
                TR[z][0]=nod[:m+1]; TR.append([nod[m:],i,j]); w=len(TR)-1; CLA[z]=4 if X[TR[z][0]].mean()>norte[1] else 0; CLA.append(4 if X[TR[w][0]].mean()>norte[1] else 0)
                for y,(q,rf) in enumerate(ANI): ANI[y]=(q,[h for x in rf for h in((z,w) if x==z else (~w,~z) if x==~z else (x,))])
            return
parte()
# donde las dos versiones oficiales no coinciden queda una linea de ida y vuelta dentro de una misma parroquia: no separa nada y se quita
def sin_vuelta(rf):
    rf=list(rf); k=0
    while len(rf)>2 and k<len(rf):
        h=(k+1)%len(rf)
        if rf[k]==~rf[h]: rf=[x for y,x in enumerate(rf) if y not in(k,h)]; k=0
        else: k+=1
    return rf
ANI=[(i,sin_vuelta(rf)) for i,rf in ANI]; usa={max(x,~x) for _,rf in ANI for x in rf}; print('lineas que no separan nada',len(TR)-len(usa))
Pr=shapely.unary_union(shapely.simplify(P.geometry[P.pro].values,200)).simplify(500); shapely.prepare(Pr); lejos=lambda nod:shapely.distance(Pr,shapely.Point(X[nod].mean(),Y[nod].mean()))>40e3
tol=lambda k,i,j,nod:(400 if lejos(nod) else 60) if k>=10 else 3 if k==1 and pu[i] and pu[j] else 12
sale=[]; quita=set()
for z,((nod,i,j),k) in enumerate(zip(TR,CLA)):
    if k==11 or z not in usa: quita.add(z); sale.append(None); continue
    s=shapely.simplify(shapely.LineString(np.c_[X[nod],Y[nod]]),tol(k,i,j,nod)); q=np.round(shapely.get_coordinates(s)).astype(int); q[:,1]-=10_000_000; q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
    if len(q)<2: quita.add(z); q=None      # tramo de menos de un metro
    sale.append(q)
nuevo={z:h for h,z in enumerate(z for z in range(len(TR)) if z not in quita)}; ref=lambda x:nuevo[x] if x>=0 else ~nuevo[~x]
# anillos de cada canton: los tramos que no son interiores, encadenados
def cadena(rs):
    pun=lambda x:(TR[x][0][0],TR[x][0][-1]) if x>=0 else (TR[~x][0][-1],TR[~x][0][0]); fu={x for x in rs if ~x not in rs}; por={}
    for x in fu: por.setdefault(pun(x)[0],[]).append(x)
    out=[]
    while por:
        x=next(iter(por.values()))[0]; an=[]; ini=pun(x)[0]
        while True:
            y=por[pun(x)[0]]; y.remove(x);
            if not y: del por[pun(x)[0]]
            f=pun(x)[1]
            if max(x,~x) not in quita: an.append(ref(x))
            if f==ini: break
            x=por[f][0]
        out.append(an)
    return out
de={}; [de.setdefault(i,[]).append(rf) for i,rf in ANI]
def rotulo(g):
    g=max(shapely.get_parts(g.simplify(40).buffer(0)),key=lambda x:x.area); l=shapely.maximum_inscribed_circle(g,tolerance=60); x,y=l.coords[0]; return int(x),int(y-10_000_000),int(l.length)
PA=[[pc[i],P.nom[i],int(pu[i]),*rotulo(P.geometry[i]),[[ref(x) for x in rf if max(x,~x) not in quita] for rf in de[i]]] for i in range(NP)]; print('rotulos',round(time.time()-t0,1),'s')
nc=dict(zip(C.DPA_CANTON,C.DPA_DESCAN)); pv=dict(zip(C.DPA_CANTON,C.DPA_DESPRO)); CN=[]
for c in dict.fromkeys(pc):
    I=[i for i in range(len(P)) if pc[i]==c]; CN.append([c,lindo(nc[c]),lindo(pv[c]).replace('Tsachilas','Tsáchilas'),*rotulo(shapely.unary_union(shapely.simplify(P.geometry[I].values,30) if I[0]>=NP else P.geometry[I].values)),cadena({x for i in I for rf in de[i] for x in rf})])
# Colombia: el borde oficial y la costa de OpenStreetMap; lo demas es solo relleno (clase 15, no se dibuja)
fr=[z for z,(t,k) in enumerate(zip(TR,CLA)) if k%10==4 and z not in quita]; pun={}; [pun.setdefault(int(n),[]).append(z) for z in fr for n in(TR[z][0][0],TR[z][0][-1])]; n0=min((n for n in pun if len(pun[n])==1),key=lambda n:np.hypot(X[n]-norte[1],Y[n]-norte[0])); cam=[]; n=n0; ya=set()
while True:
    z=next((z for z in pun[n] if z not in ya),None)
    if z is None: break
    ya.add(z); ida=TR[z][0][0]==n; cam.append(ref(z) if ida else ~ref(z)); n=int(TR[z][0][-1] if ida else TR[z][0][0])
co=max((np.array(q) for q in json.load(open(D+'costa_colombia.json'))),key=len); co=co if co[0][1]<co[-1][1] else co[::-1]; h=int(np.argmin(np.hypot(co[:,0]-X[n0],co[:,1]-Y[n0]))); co=np.vstack([[[round(X[n0]),round(Y[n0])]],co[h:]]); print('costa de Colombia: hueco con el borde oficial',round(np.hypot(*(co[1]-co[0]))),'m; frontera de',len(cam),'tramos hasta',round(X[n]),round(Y[n]))
fi=np.array([co[-1],[1_000_000,10_520_000],[1_100_000,Y[n]],[round(X[n]),round(Y[n])]]).astype(int); extra=[]
for q,k in((co,10),(fi,15)): q=q.copy(); q[:,1]-=10_000_000; extra.append((q,k))
b_=len(nuevo); CN.append(['CO','Colombia','',900000,120000,20000,[[b_,b_+1,*[~x for x in cam[::-1]]]]])
# ---------- parroquia de cada manzana: la del limite oficial; si cae fuera de su canton, la mas cercana del mismo canton y se anota la otra
g=pd.read_pickle(D+'unidades2.pkl'); J=json.load(open(D+'paquete2.json')); TOT={x['c']:x['m'][2] for x in json.load(open(D+'cantones.json',encoding='utf8'))}; G=P.geometry.values; tr=shapely.STRtree(G); MZ={}; mal=[]
for c in J:
    Q=json.loads(gzip.decompress(base64.b64decode(J[c]))); ids=Q['id']; q=g.loc[ids]; pt=shapely.points(q.px.values,q.py.values); w=np.full(len(q),-1); a_,b_=tr.query(pt,predicate='intersects'); w[a_]=b_; mio=np.array([i for i in range(NP) if pc[i]==c]); aj={}
    for h in np.where((w<0)|(w>=NP)|~np.isin(w,mio))[0]: aj[int(h)]=int(w[h]); w[h]=mio[np.argmin(shapely.distance(pt[h],G[mio]))]; mal.append((c,pc[aj[int(h)]] if aj[int(h)]>=0 else '',q.pers.iloc[h]))
    pp=np.array(Q['p']); pm=np.where(np.array(Q['nv'])>=3,pp*np.array(Q['fr'])/100,0)      # personas y personas en peligro mayor, por parroquia
    v=np.array([pm[w==i].sum() for i in mio]); m=np.floor(v).astype(int); m[np.argsort(m-v,kind='stable')[:TOT[c]-m.sum()]]+=1      # redondeo que respeta el total del canton que da el tablero
    for i,x in zip(mio,m): PA[i]+=[int(pp[w==i].sum()),int(x)]
    MZ[c]=[(w-mio[0]).tolist(),[[h,CN[[x[0] for x in CN].index(pc[v])][1]] for h,v in aj.items() if v>=0]]
print('manzanas y localidades en el borde de otro canton',len(mal),'personas',int(sum(m[2] for m in mal)),'de',int(g.pers.sum()))
# ---------- silueta del pais para la ubicacion
E['geometry']=shapely.coverage_simplify(E.geometry.values,2500); EC=[[p[:2],[np.round(shapely.get_coordinates(z.exterior)/100).astype(int).tolist() for z in shapely.get_parts(x) if z.area>4e7]] for p,x in zip(E.CODPRO,E.geometry)]
dl=lambda q:np.r_[q[:1],np.diff(q,axis=0)].ravel().tolist()
fin=dict(a=[[int(k),*dl(q)] for q,k in[*((q,k) for q,k in zip(sale,CLA) if q is not None),*extra]],p=PA,c=CN,m=MZ,e=EC); s=json.dumps(fin,ensure_ascii=False,separators=(',',':')).encode(); z=base64.b64encode(gzip.compress(s,9)).decode(); json.dump(z,open(D+'limites.json','w'))
print('vertices finales',sum(len(q) for q in sale if q is not None),'| crudo',round(len(s)/1e3),'KB | en la pagina',round(len(z)/1e3),'KB |',round(time.time()-t0,1),'s')
