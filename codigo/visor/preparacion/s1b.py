# Guarda la senal del radar (cuartos de dB) en las zonas inundables, por bloque, orbita y fecha. s1.py modo hilos
from rtc import *; import concurrent.futures as cf,sqlite3,zlib,pickle,sys,collections
from shapely.geometry import Polygon
Z=pickle.load(open('datos/zona.pkl','rb')); S=json.load(open('datos/s1_todo.json')); modo,nh=sys.argv[1],int(sys.argv[2]); SOLO=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
P=collections.defaultdict(list)
for f,o,s,bb,geo,u in S: P[(o,f[:10])].append((f,u,Polygon(geo)))
def orb(b):
    c=Z[b]['cub']; r=[o for o in(18,40) if c.get(o,0)>=.5]
    if b in('esm_0_6','esm_1_6','esm_1_5','esm_1_4','esm_2_6'): r+=[120,121]
    if b in('man_5_0','man_6_0','man_6_1','man_7_0','man_8_1','man_5_1'): r+=[91]
    return r
def fechas(o):
    D=sorted(d for (q,d) in P if q==o); sec=[d for d in D if d[:7] in('2024-08','2024-09','2024-10')]; se2=[d for d in D if d[:7] in('2025-08','2025-09','2025-10')]; t=lambda L,n:[L[int(round(i))] for i in np.linspace(0,len(L)-1,min(n,len(L)))] if L else []
    if modo=='ref': return t(sec,5)+t(se2,6)
    if modo=='nino': return [d for d in D if '2026-09-01'<=d]
    if modo=='h1': return t([d for d in D if '2026-01'<=d<'2026-06'],11)+t([d for d in D if '2026-06'<=d<'2026-09'],4)
    if modo=='h2': return [d for y in range(2015,2026) for d in t([d for d in D if d[:4]==str(y) and d[5:7]<='05'],9)]
    if modo=='seca2': return [d for d in D if d[:4] in('2019','2021','2023') and d[5:7] in('08','09','10')]
db=sqlite3.connect(f'datos/s1_{modo}.db'); db.execute('pragma journal_mode=wal'); db.execute('create table if not exists r(b text,o int,d text,h text,ok real,q blob,primary key(b,o,d))'); H={x for x in db.execute('select b,o,d from r')}
J=[(b,o,d) for b in Z for o in orb(b) for d in fechas(o) if (b,o,d) not in H and (not SOLO or b in SOLO)]; J.sort(key=lambda q:(q[2],q[1])); print(modo,'trabajos',len(J),flush=True); t0=time.time()
def una(q):
    b,o,d=q; z=Z[b]; pb=Polygon(z['e']); esc=[(f,u) for f,u,g in sorted(P[(o,d)],key=lambda x:x[0]) if g.intersects(pb)]
    if not esc: return q,None,0,None
    y,x,h,w=z['v']
    try: s=recorta(b[:3],x,y,w,h,esc,nivel=1)
    except Exception as e: return q,'ERR '+str(e)[:80],0,None
    if s is None: return q,None,0,None
    j,i=int(b.split('_')[1])*1000,int(b.split('_')[2])*1000; bw=5750-i if b[:3]=='man' and i+1000>5750 else 1000
    if b[:3]=='esm' and i+1000>7050: bw=7050-i
    r=z['z']//bw+j-y; c=z['z']%bw+i-x; v=s[r,c]; ok=v>-32000; a=np.where(ok,np.clip(np.round(v/2.5),-127,127),-128).astype('int8'); return q,esc[0][0][11:16],float(ok.mean()),zlib.compress(a.tobytes(),3)
n=er=0; bys=0
with cf.ThreadPoolExecutor(nh) as X:
    pend=set(); it=iter(J); fin=False
    while pend or not fin:
        while len(pend)<nh*3 and not fin:
            try: pend.add(X.submit(una,next(it)))
            except StopIteration: fin=True
        if not pend: break
        L,pend=cf.wait(pend,return_when=cf.FIRST_COMPLETED)
        for f in L:
            q,h,ok,z=f.result(); n+=1
            if h and h.startswith('ERR'): er+=1; print(q,h,flush=True); continue
            db.execute('insert or replace into r values(?,?,?,?,?,?)',(*q,h or '',ok,z)); bys+=len(z or b'')
            if n%50==0: db.commit()
            if n%200==0: print(n,len(J),er,'%.0f MB'%(bys/1e6),'%.0f s'%(time.time()-t0),flush=True)
db.commit(); print('fin',modo,n,'errores',er,'%.0f MB'%(bys/1e6),'%.0f s'%(time.time()-t0),flush=True)
