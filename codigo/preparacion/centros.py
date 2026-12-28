# Centro de la gente en peligro de cada canton. De ahi salen la hora en que se oculta el sol y la vista inicial del mapa
import pandas as pd
from pyproj import Transformer
from rutas import DATOS as D
TI=Transformer.from_crs(32717,4326,always_xy=True); g=pd.read_pickle(D+'unidades.pkl'); z=g[(g.np>=2)&(g.e_pers>0)].copy(); z['w']=z.e_pers*z.np
c=z.groupby('c').apply(lambda q:pd.Series(dict(x=(q.px*q.w).sum()/q.w.sum(),y=(q.py*q.w).sum()/q.w.sum())),include_groups=False); c['lon'],c['lat']=TI.transform(c.x.values,c.y.values)
c.to_pickle(D+'centros.pkl'); print(c[['lat','lon']].round(3).to_string())
