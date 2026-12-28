# Cuanto cambia el resultado al mover los limites y al dejar fuera un temporal
import pandas as pd,numpy as np
from rutas import LLUVIA
r=pd.read_pickle(LLUVIA+'regla.pkl'); e=r.m>0; D=r.m.sum(); N=14
M={'EC+AI':['ecmwf_ifs025','ecmwf_aifs025_single'],'EC+AI+GFS':['ecmwf_ifs025','ecmwf_aifs025_single','gfs_seamless'],'EC+AI+GFS+ICON':['ecmwf_ifs025','ecmwf_aifs025_single','gfs_seamless','icon_seamless'],'los 5':['ecmwf_ifs025','ecmwf_aifs025_single','gfs_seamless','icon_seamless','gem_seamless']}
g=r.nmm>=50
for n,c in M.items():
    mx=r[c].max(axis=1)
    for T in(25,30,35,40):
        L=[]
        for F in(12,15,18,20,22,25):
            k=((r.p72>=T)&(mx>=F))|(r.p72>=150); L.append(f"{F}: {int((k&e).sum())}/9 {int(r.m[k].sum())}m {k.sum()/N:.1f}n")
        print(f"{n:16s} 72h>={T} | "+' | '.join(L))
print('--- lluvia fuerte sin muertos: cuantas noches de >=50 mm atrapa EC+AI 30/15:',round(100*((((r.p72>=30)&(r[M['EC+AI']].max(axis=1)>=15))|(r.p72>=150))&g).sum()/g.sum()),'% de',int(g.sum()))
mx=r[M['EC+AI']].max(axis=1); k=((r.p72>=30)&(mx>=15))|(r.p72>=150); print('por sitio',k.groupby(r.sitio).sum().to_dict()); print('ordenes',int(k.sum()),'con <5 mm',int((k&(r.nmm<5)).sum()),'con >=20',int((k&(r.nmm>=20)).sum()),'con >=50',int((k&g).sum())); kl=((r.p72L>=30)&(mx>=15))|(r.p72L>=150); print('con satelite 6 h atrasado:',int((kl&e).sum()),'/9',int(r.m[kl].sum()),'m',round(kl.sum()/N,1),'noches; fallan',[(a,b) for a,b in zip(r.sitio[e&~kl],r.noche[e&~kl])])
P=(r.p72>=30)|(mx>=15); print('nivel PREPARAR (cualquiera de los dos):',int((P&e).sum()),'/9',int(r.m[P].sum()),'m',round(P.sum()/N,1),'noches; noches >=50 mm fuera de todo aviso:',int((g&~P).sum()),'de',int(g.sum()))
import itertools
T={'25-27 nov':('2026-11-24','2026-11-27'),'3-6 dic':('2026-12-03','2026-12-06'),'16-18 dic':('2026-12-15','2026-12-18'),'24-25 dic':('2026-12-23','2026-12-26')}; r['d']=pd.to_datetime(r.noche); r['mx2']=mx; G=list(itertools.product((20,30,40,50,60),(10,15,20,25,30),(100,150,999))); K=lambda q,x:((q.p72>=x[0])&(q.mx2>=x[1]))|(q.p72>=x[2]); a=b=0
for n,(x,y) in T.items():
    te=(r.d>=x)&(r.d<=y); tr=r[~te]; q=r[te]; best=max(G,key=lambda h:((K(tr,h)&(tr.m>0)).sum() if K(tr,h).mean()<=.26 else -1,-K(tr,h).mean())); o=K(q,best); a+=int((o&(q.m>0)).sum()); b+=int(q.m[o].sum()); print('sin',n,best,int((o&(q.m>0)).sum()),'/',int((q.m>0).sum()))
print('fuera de muestra EC+AI:',a,'/9',b,'/',D)
