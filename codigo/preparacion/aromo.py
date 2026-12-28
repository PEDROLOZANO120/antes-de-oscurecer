# La muerte de la quebrada El Aromo (Manta, 25 de noviembre, 18:55) en su propia celda, con la misma regla
import requests,pandas as pd,numpy as np
from rutas import LLUVIA as W
Z=[np.load(W+f'p{i}.npz') for i in(1,2,3)]; t=np.concatenate([z['t'] for z in Z]); R=np.concatenate([z['mmh'] for z in Z]); o=np.argsort(t); t=t[o]; R=R[o]; t,u=np.unique(t,return_index=True); R=R[u]
for n,la,lo in(('El Aromo',-1.05,-80.838),('El Aromo, quebrada',-1.0501,-80.8323),('San Lorenzo de Manta',-1.07,-80.905),('Manta ciudad',-.965,-80.72)):
    f=int((1.5-la)/.1); c=int((lo+81.2)/.1); s=pd.Series(R[:,f,c]*.5,index=pd.to_datetime(t)-pd.Timedelta(hours=5))
    j=requests.get('https://previous-runs-api.open-meteo.com/v1/forecast',params=dict(latitude=la,longitude=lo,hourly='precipitation_previous_day1',models='ecmwf_ifs025,ecmwf_aifs025_single',start_date='2026-11-24',end_date='2026-11-27',timezone='America/Guayaquil'),timeout=40).json(); h=pd.DataFrame(j['hourly']); h['time']=pd.to_datetime(h.time); h=h.set_index('time').astype(float)
    for d in(pd.Timestamp('2026-11-24'),pd.Timestamp('2026-11-25')):
        q=lambda a,b,x: x[(x.index>d+pd.Timedelta(hours=a))&(x.index<=d+pd.Timedelta(hours=b))].sum()
        p=q(-56,10,s)+q(10,16,h).max(); no=q(18,32,h).max(); e='Salir' if (p>=30 and no>=15) or p>=150 else 'Preparar' if no>=15 or(p>=30 and no>=8) or p>=100 else 'Vigilar'
        print(f"{n:22s} celda {f},{c} | {d.date()} | 72h {p:.1f} (satelite completo {q(-56,16,s):.1f}) noche esperada {no:.1f} -> {e} | cayo 16-19 h {q(16,19,s):.1f}, 14-19 h {q(14,19,s):.1f}, noche {q(18,32,s):.1f}")
