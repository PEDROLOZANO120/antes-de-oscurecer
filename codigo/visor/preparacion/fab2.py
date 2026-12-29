# Baja solo las baldosas necesarias de FABDEM leyendo el zip por partes
import requests,struct,zlib,os,concurrent.futures as cf,time
B='https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/'; Z={'S10W090-N00W080_FABDEM_V1-2.zip':['S02W082','S02W081','S01W082','S01W081'],'S10W080-N00W070_FABDEM_V1-2.zip':['S02W080','S02W079','S01W080','S01W079'],'N00W090-N10W080_FABDEM_V1-2.zip':['N00W081'],'N00W080-N10W070_FABDEM_V1-2.zip':['N00W080','N00W079','N01W080','N01W079']}
def rg(n,a,b):
    for i in range(4):
        try: r=requests.get(B+n,headers={'Range':f'bytes={a}-{b}'},timeout=120); assert r.status_code==206; return r.content
        except Exception as e: er=e; time.sleep(2)
    raise er
def lista(n):
    L=int(requests.head(B+n,timeout=30).headers['content-length']); d=rg(n,L-70000 if L>70000 else 0,L-1); i=d.rfind(b'PK\x05\x06'); s,o=struct.unpack('<II',d[i+12:i+20]); c=d[len(d)-(L-o):]; p=0; R=[]
    while c[p:p+4]==b'PK\x01\x02':
        m,=struct.unpack('<H',c[p+10:p+12]); cs,us=struct.unpack('<II',c[p+20:p+28]); a,b,k=struct.unpack('<HHH',c[p+28:p+34]); of,=struct.unpack('<I',c[p+42:p+46]); x=c[p+46+a:p+46+a+b]; of=struct.unpack('<Q',x[4:12])[0] if of==0xFFFFFFFF and x[:2]==b'\x01\x00' else of; R.append((c[p+46:p+46+a].decode(),m,cs,us,of)); p+=46+a+b+k
    return R
J=[]
for n,q in Z.items():
    L=lista(n); print(n,len(L),[(x[0],round(x[2]/1e6)) for x in L if any(t in x[0] for t in q)]); J+=[(n,*x) for x in L if any(x[0].split('/')[-1].startswith(t) for t in q) and x[0].endswith('.tif')]
def una(j):
    n,f,m,cs,us,of=j; o='fab/'+f.split('/')[-1]
    if os.path.exists(o) and os.path.getsize(o)==us: return o
    h=rg(n,of,of+29); a,b=struct.unpack('<HH',h[26:30]); d=rg(n,of+30+a+b,of+30+a+b+cs-1); d=zlib.decompress(d,-15) if m==8 else d; assert len(d)==us; open(o,'wb').write(d); return o
print(sum(j[3] for j in J)/1e6,'MB en total',len(J)); t=time.time()
with cf.ThreadPoolExecutor(4) as x: print(list(x.map(una,J)),'%.0f s'%(time.time()-t))
