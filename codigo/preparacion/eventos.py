# ¿A que hora habrian saltado los umbrales de otros paises antes de cada evento mortal? Lluvia IMERG cada media hora
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from rutas import LLUVIA as W
Z=[np.load(W+f'p{i}.npz') for i in(1,2,3)]
t=pd.DatetimeIndex(np.concatenate([z['t'] for z in Z]))-pd.Timedelta('5h'); A=np.concatenate([z['mmh'] for z in Z])/2
o=np.argsort(t.values); t=t[o]; A=A[o]; k=~t.duplicated(); t=t[k]; A=A[k]
def serie(la,lo): return pd.Series(A[:,int((1.5-la)/.1),int((lo+81.2)/.1)],index=t)
def maxv(la,lo):
    r,c=int((1.5-la)/.1),int((lo+81.2)/.1); return pd.Series(A[:,max(r-1,0):r+2,max(c-1,0):c+2].max(axis=(1,2)),index=t)
E=[('San Vicente, Los Tres Ceibos','2026-11-27 01:00',-.59,-80.40,2,'desliz.'),('San Vicente, aluvion','2026-12-05 01:28',-.58,-80.38,6,'quebrada'),('Rocafuerte, Sosote','2026-12-05 02:00',-.958,-80.465,1,'quebrada'),('Nuevo Israel, Sto. Domingo','2026-12-05 23:00',-.17,-79.33,5,'desliz.'),
('San Vicente, 2.o aluvion','2026-12-18 07:00',-.58,-80.38,21,'quebrada'),('Manta, 2 de Agosto','2026-12-18 08:30',-.965,-80.72,1,'desliz.'),('Manta, rio (Eloy Alfaro)','2026-12-18 09:13',-.965,-80.72,1,'rio'),
('Esmeraldas, Las Orquideas','2026-12-25 06:00',.918,-79.685,9,'desliz.'),('Atacames, Sua','2026-12-25 06:06',.86,-79.875,4,'desliz.'),('Esmeraldas, Santas Vainas','2026-12-25 08:42',.966,-79.662,3,'desliz.'),('Esmeraldas, El Embudo','2026-12-25 10:34',.95,-79.66,1,'desliz.'),('Jipijapa, El Juron','2026-11-25 17:20',-1.283,-80.707,1,'rio'),('Manta, El Aromo','2026-11-25 18:55',-1.05,-80.838,1,'quebrada')]
if __name__=='__main__':
    U=[('16h d-1: 60mm/72h',None),('40/1h',(2,40)),('30/1h',(2,30)),('50/3h',(6,50)),('60/24h',(48,60)),('80/24h',(48,80)),('100/24h',(48,100)),('150/24h',(48,150)),('60/72h',(144,60)),('80/72h',(144,80)),('100/72h',(144,100)),('150/72h',(144,150)),('200/96h',(192,200))]
    for n,f,la,lo,m,tp in E:
        s=serie(la,lo); f=pd.Timestamp(f); d=f.normalize()-pd.Timedelta('1D') if f.hour<16 else f.normalize(); c=d+pd.Timedelta('16h'); g=lambda h,x: s[(s.index>x-pd.Timedelta(f'{h}h'))&(s.index<=x)].sum()
        if c>f: c-=pd.Timedelta('1D')
        L=[]
        for nm,p in U[1:]:
            w=s.rolling(p[0]).sum(); w=w[(w.index<=f)&(w.index>=f-pd.Timedelta('72h'))]; q=w[w>=p[1]]
            if not len(q): L.append(f'{nm}: no'); continue
            # inicio del ultimo tramo continuo por encima del umbral antes del evento
            up=(w>=p[1]); last=q.index[-1]; st=last
            for x in reversed(w.index[w.index<=last]):
                if up[x]: st=x
                else: break
            L.append(f"{nm}: {(f-st).total_seconds()/3600:.1f}h"+('' if f-last<pd.Timedelta('3h') else f'(cae {(f-last).total_seconds()/3600:.0f}h antes)'))
        print(f"\n{n} | {f:%d-%m %H:%M} | {m} muertos | {tp}\n   a las 16h previas: 24h {g(24,c):.0f}, 72h {g(72,c):.0f}, 7d {g(168,c):.0f}, 25d {g(600,c):.0f} mm | hasta el evento: 24h {g(24,f):.0f}, 72h {g(72,f):.0f}, 96h {g(96,f):.0f}\n   antelacion: "+' | '.join(L))
