# Compara la red de limites del tablero con las capas oficiales: distancia, superficie, gente por parroquia y gente en zonas de borde
import json,gzip,base64,numpy as np,pandas as pd,geopandas as gpd,shapely,time
from rutas import DATOS as D,PARROQUIAS,CANTONES
t0=time.time(); abre=lambda b:json.loads(gzip.decompress(base64.b64decode(b))); capa=lambda z:'/vsizip/'+z+'/'+z.split('/')[-1].replace('.zip','.shp') if z.endswith('.zip') and 'CONALI' in z else z
L=abre(open(D+'limites.json').read()); C=json.load(open(D+'cantones.json',encoding='utf8')); J={k:abre(v) for k,v in json.load(open(D+'paquete2.json')).items()}; PR={'08':'Esmeraldas','13':'Manabí'}; g=pd.read_pickle(D+'unidades2.pkl')
A=[np.array(a[1:]).reshape(-1,2).cumsum(0)+[0,10_000_000] for a in L['a']]; K=[a[0]%10 for a in L['a']]; ab=lambda r:~r if r<0 else r
P=gpd.read_file(capa(PARROQUIAS),where="CODPRO in ('08','13')",engine='pyogrio'); N=gpd.read_file(capa(CANTONES),engine='pyogrio'); N=N[N.DPA_CANTON.str[:2].isin(list(PR))].set_index('DPA_CANTON').geometry
# ---------- distancia a la linea oficial, cada 120 m
def segm(G): c,i=shapely.get_coordinates(shapely.get_parts(shapely.boundary(np.asarray(G))),return_index=True); k=i[1:]==i[:-1]; return shapely.linestrings(np.stack([c[:-1][k],c[1:][k]],1))
O=np.concatenate([segm(P.geometry.values),segm(N.values)]); T=shapely.STRtree(O)
for p,n in PR.items():
    mio={ab(r) for q in L['p'] if q[0][:2]==p and q[1]!='Sosote' for an in q[6] for r in an}; so={ab(r) for q in L['p'] if q[1]=='Sosote' for an in q[6] for r in an}      # la linea de Sosote es del INEC
    for k,t in((0,'costa'),(1,'parroquia'),(2,'canton'),(3,'provincia'),(4,'pais')):
        I=[j for j in mio-so if K[j]==k]
        if I: q=shapely.points(np.vstack([shapely.get_coordinates(shapely.segmentize(shapely.LineString(A[j]),120)) for j in I])); d=shapely.distance(q,O[T.nearest(q)]); print(f'{n}, linea de {t}: {sum(shapely.length(shapely.LineString(A[j])) for j in I)/1e3:.0f} km, se aparta {d.mean():.1f} m en promedio y {d.max():.0f} m como mucho')
# ---------- superficie y suma de personas
def zona(R):
    o=None
    for r in R:
        q=[]; [q.append((A[x] if x>=0 else A[~x][::-1])[1 if q else 0:]) for x in r]; q=shapely.make_valid(shapely.Polygon(np.vstack(q))); o=q if o is None else shapely.symmetric_difference(o,q)
    return o
dif=[100*abs(zona(c[6]).area/N[c[0]].area-1) for c in L['c'] if c[0][:2] in PR]; print(f'superficie de los {len(dif)} cantones: cambia {max(dif):.3f} % como mucho')
mal=[c['n'] for c in C if sum(p[7] for p in L['p'] if p[0]==c['c'])!=sum(J[c['c']]['p']) or sum(p[8] for p in L['p'] if p[0]==c['c'])!=c['m'][2]]; print('cantones donde las parroquias no suman igual:',mal or 'ninguno')
# ---------- gente que el limite pone en otro lado que el codigo del censo. Las parroquias urbanas de una ciudad cuentan como una sola, igual que en el censo
ids=[i for c in J for i in J[c]['id']]; q=g.loc[ids].copy(); q['pr']=[c[:2] for c in J for _ in J[c]['id']]; q['c']=[c for c in J for _ in J[c]['id']]
a,b=shapely.STRtree(P.geometry.values).query(shapely.points(q.px.values,q.py.values),predicate='intersects'); w=np.full(len(q),-1); w[a]=b; nom=[f'{x}, cabecera' if e=='URBANA' else f'{x}, {y}' for x,y,e in zip(P.CANTON,P.PARROQUIA,P.ESTADO)]; q['l']=[nom[i] if i>=0 else 'fuera' for i in w]; q['cod']=q.index.astype(str).str[:6]
s=q.groupby(['cod','l']).pers.sum().reset_index().sort_values('pers'); s=s[s.l!='fuera'].groupby('cod').l.last(); q['bien']=q.l==q.cod.map(s)
for p,n in PR.items(): m=q[(q.pr==p)&~q.bien]; o=[J[c]['p'][i] for c in J if c[:2]==p for i,_ in(L['m'][c][1].items() if isinstance(L['m'][c][1],dict) else L['m'][c][1])]; print(f'{n}: en otra parroquia que la del censo, {len(m)} manzanas o localidades con {int(m.pers.sum())} personas; en otro canton o fuera, {len(o)} con {sum(o)}')
print(round(time.time()-t0,1),'s')
