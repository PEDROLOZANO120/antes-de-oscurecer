# Agua fuera de su sitio en cada pasada del radar, por bloque. Seco = ago-oct 2024 y 2025 + jun-sep 2026. agua2.py parte partes
import sqlite3,zlib,pickle,numpy as np,collections,sys,os,time; from scipy.ndimage import label
p,n=int(sys.argv[1]),int(sys.argv[2]); Z=pickle.load(open('datos/zona.pkl','rb')); R=pickle.load(open('datos/ref.pkl','rb')); B=sorted(Z,key=lambda b:-len(Z[b]['z']))[p::n]; t0=time.time()
DB={k:sqlite3.connect(f'file:datos/{f}.db?mode=ro',uri=True) for k,f in(('ref','s1'),('nino','s1_nino'),('h1','s1_h1'),('h2','s1_h2')) if os.path.exists(f'datos/{f}.db')}
def lee(q): return np.frombuffer(zlib.decompress(q),'int8').astype('int16')
for b in B:
    z=Z[b]; m=len(z['z']); ref=R[b]; bw=5750-1000*int(b.split('_')[2]) if b.startswith('man') and 1000*int(b.split('_')[2])+1000>5750 else min(1000,7050-1000*int(b.split('_')[2])) if b.startswith('esm') else 1000; bh=int(z['z'].max()//bw)+1
    def limpia(f):                                             # quita motas de menos de 3 puntos
        I=np.zeros(bh*bw,bool); I[z['z'][f]]=True; I=I.reshape(bh,bw); L,k=label(I,np.ones((3,3)))
        if not k: return f
        s=np.bincount(L.ravel()); s[0]=0; return (s[L]>=3).ravel()[z['z']]
    A={}; sec=np.zeros(m,'uint16'); ns=np.zeros(m,'uint16'); pro=np.zeros(m,'uint16')
    for k,D in DB.items():
        for o,d,h,ok,q in D.execute('select o,d,h,ok,q from r where b=? and ok>.05',(b,)):
            if o not in ref: continue
            a=lee(q); me=ref[o]['med'].astype('int16'); s=(a!=-128)&(me!=-128); f=(a<-50)&(a-me<=-12)&s; bajo=(a<-54)&s
            if k=='ref' or '2026-06'<=d<'2026-10': sec+=f; ns+=s; pro+=bajo
            if k!='ref': A[(d,o)]=(h,f,s)
    N=np.maximum(ns,1); hab=(sec>=.10*N)|(pro>=.35*N); X={}
    for k,(h,f,s) in A.items(): f=limpia(f&~hab); X[k]=(h,zlib.compress(np.packbits(f).tobytes(),6),zlib.compress(np.packbits(s).tobytes(),1),np.bincount(z['par'],weights=f,minlength=256).astype('int32'),np.bincount(z['par'],weights=s,minlength=256).astype('int32'))
    me=np.max(np.stack([np.where(x['med']==-128,127,x['med']) for x in ref.values()]),0); ve=(me<=-34)&(me!=127)
    pickle.dump(dict(m=m,bw=bw,bh=bh,hab=np.packbits(hab),ve=np.packbits(ve),ns=ns,X=X),open(f'datos/bl/a2_{b}.pkl','wb')); print(b,len(X),'pasadas, habitual km2 %.1f'%(hab.sum()*9e-4),'puede ver km2 %.1f'%((ve&~hab).sum()*9e-4),'%.0f s'%(time.time()-t0),flush=True)
print('fin')
