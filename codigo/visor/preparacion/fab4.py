# Las dos baldosas que faltan, por trozos de 4 MB
import sys,site; sys.path.append(site.getusersitepackages()); s=open('fab2.py',encoding='utf8').read().split("print(sum(j[3]")[0]; exec(s)
for j in J:
    n,f,m,cs,us,of=j; o='fab/'+f.split('/')[-1]
    if os.path.exists(o): continue
    h=rg(n,of,of+29); a,b=struct.unpack('<HH',h[26:30]); s0=of+30+a+b; P=[(i,min(i+4000000,cs)-1) for i in range(0,cs,4000000)]
    with cf.ThreadPoolExecutor(4) as x: d=b''.join(x.map(lambda q:rg(n,s0+q[0],s0+q[1]),P))
    d=zlib.decompress(d,-15) if m==8 else d; assert len(d)==us; open(o,'wb').write(d); print(o,us,flush=True)
print('fin')
