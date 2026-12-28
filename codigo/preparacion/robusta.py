# Resultado con otras reglas, quitando un modelo a la vez y con el satelite corregido
import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from rutas import LLUVIA
r=pd.read_pickle(LLUVIA+'regla.pkl'); mod=['ecmwf_ifs025','gfs_seamless','icon_seamless','gem_seamless','ecmwf_aifs025_single']; e=r.m>0; N=14; D=r.m.sum()
def rep(t,k,q=r): print(f"{t:52s} ev {int((k&e).sum())}/{int(e.sum())} muertos {int(r.m[k].sum())}/{D} noches/50 media {k.sum()/N:.1f} (min {k.groupby(r.sitio).sum().min()}, max {k.groupby(r.sitio).sum().max()}) fallan: {[(a,b[5:]) for a,b in zip(r.sitio[e&~k],r.noche[e&~k])]}")
rep('A: 72h>=40 y mx>=20',(r.p72>=40)&(r.mx>=20)); rep('B: A o 72h>=150',((r.p72>=40)&(r.mx>=20))|(r.p72>=150)); rep('C: (72h>=40 y mx>=15) o 150',((r.p72>=40)&(r.mx>=15))|(r.p72>=150)); rep('D: (72h>=30 y mx>=20) o 150',((r.p72>=30)&(r.mx>=20))|(r.p72>=150)); rep('E: (72h>=30 y mx>=15) o 150',((r.p72>=30)&(r.mx>=15))|(r.p72>=150)); rep('F: (72h>=50 y mx>=20) o 150',((r.p72>=50)&(r.mx>=20))|(r.p72>=150)); rep('G: (7d>=80 y mx>=20) o 72h>=150',((r.p7>=80)&(r.mx>=20))|(r.p72>=150)); rep('H: (7d>=100 y mx>=20) o 72h>=150',((r.p7>=100)&(r.mx>=20))|(r.p72>=150))
print('--- quitando un modelo a la vez, regla D');
for x in mod:
    mx=r[[c for c in mod if c!=x]].max(axis=1); rep('sin '+x,((r.p72>=30)&(mx>=20))|(r.p72>=150))
for a in(['ecmwf_ifs025','ecmwf_aifs025_single'],['ecmwf_ifs025','gfs_seamless','ecmwf_aifs025_single'],['ecmwf_aifs025_single']): rep('solo '+'+'.join(a),((r.p72>=30)&(r[a].max(axis=1)>=20))|(r.p72>=150))
print('--- por satelite sesgado: si la lluvia real fuera 2/3 de la del satelite');
for f in(.67,.8): p=r.p72*f; rep(f'D con lluvia x{f}',((p>=30)&(r.mx>=20))|(p>=150))
print('--- con satelite atrasado 6 h'); rep('D atrasada',((r.p72L>=30)&(r.mx>=20))|(r.p72L>=150))
k=((r.p72>=30)&(r.mx>=20))|(r.p72>=150); print('--- noches seguidas/por mes'); print(r[k].groupby('noche').size().sort_values(ascending=False).head(12).to_dict());
g=r.nmm>=50; print('de las noches con orden (D), llovio >=50 mm en',round(100*(k&g).sum()/k.sum()),'% ; >=20 mm en',round(100*(k&(r.nmm>=20)).sum()/k.sum()),'% | sin orden y >=50mm:',int((~k&g).sum()),'de',int(g.sum()))
# azar: ¿cuanto acertaria una regla que ordena al azar el mismo numero de noches?
rng=np.random.default_rng(1); ks=k.values; h=[(np.concatenate([rng.permutation(ks[r.sitio.values==s]) for s in r.sitio.unique()])[np.argsort(np.concatenate([np.where(r.sitio.values==s)[0] for s in r.sitio.unique()]))]&e.values).sum() for _ in range(2000)]; print('al azar acertaria en promedio',np.mean(h).round(1),'de 9; prob de >=8:',np.mean(np.array(h)>=8),'>=7:',np.mean(np.array(h)>=7))
