# Referencia de epoca seca por bloque y orbita, y cuantas veces el punto parece agua en seco (rios, mar, piscinas, arrozal con riego)
import sqlite3,zlib,pickle,numpy as np,collections
D=sqlite3.connect('file:datos/s1.db?mode=ro',uri=True); Z=pickle.load(open('datos/zona.pkl','rb')); R={}; n=collections.Counter()
for b,z in Z.items():
    m=len(z['z']); R[b]={}
    for (o,) in D.execute('select distinct o from r where b=? and ok>.2 order by o',(b,)).fetchall():
        A=np.stack([np.frombuffer(zlib.decompress(q),'int8') for (q,) in D.execute('select q from r where b=? and o=? and ok>.2 order by d',(b,o))]).astype('float32')/4; A[A<=-31.9]=np.nan
        v=np.isfinite(A).sum(0); med=np.nanmedian(A,0); w=(A<-12.5); des=(A<-12.5)&(A-med<=-3); R[b][o]=dict(med=np.where(np.isfinite(med),np.round(med*4),-128).astype('int8'),n=v.astype('uint8'),w=w.sum(0).astype('uint8'),des=des.sum(0).astype('uint8')); n[o]+=1
pickle.dump(R,open('datos/ref.pkl','wb')); print(len(R),dict(n));
import itertools
for b in('man_4_2','man_4_3','man_5_1','esm_1_5','esm_2_2','esm_4_3'):
    print(b,{o:dict(fechas=int(np.median(q['n'])),agua_siempre=round(float((q['med']<-15*4).mean()),3),arbol=round(float((q['med']>-8.5*4).mean()),2),medio=round(float(((q['med']<=-8.5*4)&(q['med']>=-15*4)).mean()),2),falsas_km2=round(float(q['des'].sum()/np.median(q['n'])*9e-4),1)) for o,q in R[b].items()})
