# Ubica los sectores de los informes oficiales con los nombres de lugares de OpenStreetMap y las parroquias oficiales
import json,re,unicodedata,pickle,collections,numpy as np,pandas as pd
from shapely.geometry import Point
from difflib import SequenceMatcher
nz=lambda s:re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())).strip()
P=pickle.load(open('datos/parroquias.pkl','rb')); E=json.load(open('datos/sngr_eventos.json',encoding='utf8')); O=pd.read_pickle('../datos/osm.pkl'); U=pd.read_pickle('../datos/unidades2.pkl'); C={c['c']:c for c in json.load(open('../datos/cantones.json',encoding='utf8'))}
# cabeza de cada parroquia: el punto con mas gente alrededor
from shapely import contains_xy
cab={}
for p in P:
    u=U[(U.c==p['c'])]; q=u[contains_xy(p['g'],u.px.values,(u.py-1e7).values)]; p['pob']=int(q.pers.sum())
    if len(q): k=q.pers.values; w=[k[np.hypot(q.px-a,q.py-b)<1200].sum() for a,b in zip(q.px.values[:400],q.py.values[:400])] if len(q)>400 else [k[np.hypot(q.px-a,q.py-b)<1200].sum() for a,b in zip(q.px,q.py)]; i=int(np.argmax(w)); cab[p['i']]=(float(q.px.iloc[i]),float(q.py.iloc[i])-1e7)
AL={'puerto de manta':'manta','santa ana de vuelta larga':'santa ana','san pablo de pueblo nuevo':'san pablo','san pablo pueblo nuevo':'san pablo','gral eloy alfaro':'eloy alfaro','general eloy alfaro':'eloy alfaro','leonidas proano':'leonidas proano','dr miguel moran licio':'dr miguel moran lucio','rosa zarate':'rosa zarate'}
def parro(c,s):
    s=nz(s); s=AL.get(s,s); L=[p for p in P if p['c']==c]; b=[(SequenceMatcher(None,s,nz(p['n'])).ratio()+(.3 if nz(p['n']) in s or s in nz(p['n']) else 0),p) for p in L]; b.sort(key=lambda q:-q[0]); return b[0][1] if b and b[0][0]>=.72 else None
quita=r'^(el |la |los |las |varios sectores|sectores?|barrios?|recintos?|comunidad(es)?|comuna|sitios?|cdla|ciudadela|via|calles?|av|avenida|rio|estero|parroquia|centro de|de |del |y |en |km \d+)+ ?'
N=collections.defaultdict(list)
for r in O.itertuples(): N[r.c].append((nz(r.n),r.n,r.x,r.y-1e7,r.t))
R=[]; cu=collections.Counter()
for e in E:
    p=parro(e['c'],e['parroquia'] or ''); T=[t for t in re.split(r'[,;/()\n]| y | e | - |–',e['sector'] or '') if len(nz(t))>=4]; sit=[]
    for t in T:
        a=nz(t); b=re.sub(quita,'',a).strip(); cand=[(q,2 if q[0]==a else 1) for q in N[e['c']] if len(b)>=4 and (q[0]==a or q[0]==b or re.sub(quita,'',q[0])==b)]
        if not cand: continue
        d=[(p['g'].distance(Point(q[2],q[3])) if p else 0,-m,q) for q,m in cand]; d.sort(key=lambda z:(z[0],z[1]));
        if d[0][0]<4000: sit.append((d[0][2][1],round(d[0][2][2]),round(d[0][2][3]),'A' if d[0][0]<=0 else 'B',len([z for z in d if z[0]<=0])))
    e['p']=p['i'] if p else None; e['sit']=sit; cu['A' if any(s[3]=='A' for s in sit) else 'B' if sit else 'C' if p else 'sin']+=1; R.append(e)
json.dump(R,open('datos/reportes.json','w',encoding='utf8'),ensure_ascii=False); pickle.dump(dict(cab=cab,pob={p['i']:p['pob'] for p in P}),open('datos/cabeceras.pkl','wb')); print(cu); print([(e['c'],e['parroquia'],e['sector'][:50]) for e in R if e['p'] is None][:12]); print([(e['sector'][:60],e['sit']) for e in R if e['sit']][:12]); print(sum(cab.keys().__len__() for _ in [0]),'cabeceras',sum(p['pob'] for p in P))
