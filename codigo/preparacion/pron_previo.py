# Pronostico hecho 1 dia antes (Open-Meteo previous-runs) para la noche 18-08 h, 14 sitios, 50 noches
import requests,pandas as pd,numpy as np,json,warnings; warnings.filterwarnings('ignore')
from rutas import LLUVIA as W
S={'San Vicente':(-.58,-80.38),'Esmeraldas':(.95,-79.66),'Atacames':(.87,-79.85),'Muisne':(.61,-80.02),'Quininde':(.33,-79.47),'Pedernales':(.07,-80.05),'Jama':(-.20,-80.26),'Chone':(-.70,-80.09),'Portoviejo':(-1.05,-80.45),'Manta':(-.965,-80.72),'Jipijapa':(-1.35,-80.58),'Puerto Lopez':(-1.56,-80.81),'Nuevo Israel':(-.17,-79.33),'Sosote':(-.958,-80.465)}
mod=['ecmwf_ifs025','gfs_seamless','icon_seamless','gem_seamless','ecmwf_aifs025_single']
r=requests.get('https://previous-runs-api.open-meteo.com/v1/forecast',params=dict(latitude=','.join(str(v[0]) for v in S.values()),longitude=','.join(str(v[1]) for v in S.values()),hourly='precipitation_previous_day1',models=','.join(mod),start_date='2026-11-08',end_date='2026-12-28',timezone='America/Guayaquil'),timeout=60)
print(r.status_code,len(r.content)); j=r.json(); j=j if isinstance(j,list) else [j]; print(str(j[0])[:300] if r.status_code!=200 else list(j[0]['hourly']))
F=[]
for n,q in zip(S,j):
    h=pd.DataFrame(q['hourly']); h['time']=pd.to_datetime(h.time); h=h.set_index('time').astype(float)
    for d in pd.date_range('2026-11-08','2026-12-27'):
        w=h[(h.index>d+pd.Timedelta('18h'))&(h.index<=d+pd.Timedelta('32h'))]; F.append(dict(sitio=n,noche=d.date().isoformat(),**{k.replace('precipitation_previous_day1_',''):(v.sum() if v.notna().sum()>=12 else np.nan) for k,v in w.items()}))
F=pd.DataFrame(F); F.to_pickle(W+'pron1.pkl'); print(F.isna().mean().round(2).to_dict()); print(F.describe().round(1).to_string())
