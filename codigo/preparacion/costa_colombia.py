# Costa de Colombia junto a la frontera, de OpenStreetMap, para no pintarla como mar en el mapa de San Lorenzo
import requests,json,time,numpy as np,shapely; from pyproj import Transformer; from rutas import DATOS as D
Q='[out:json][timeout:60];way["natural"="coastline"](1.40,-79.20,2.70,-78.00);out geom;'; r=None
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass-api.de/api/interpreter'):
    try:
        r=requests.post(u,data={'data':Q},headers={'User-Agent':'consulta-academica/1.0'},timeout=45); print(u.split('/')[2],r.status_code,len(r.content))
        if r.ok: break
    except Exception as e: print(u.split('/')[2],type(e).__name__)
    time.sleep(3)
W=[np.array([[p['lon'],p['lat']] for p in w['geometry']]) for w in r.json()['elements'] if len(w.get('geometry',[]))>1]; T=Transformer.from_crs(4326,32717,always_xy=True)
L=shapely.line_merge(shapely.multilinestrings([shapely.LineString(np.c_[T.transform(w[:,0],w[:,1])]) for w in W])); L=sorted(shapely.get_parts(L),key=lambda x:-x.length)
print('lineas',len(L),[(round(x.length/1e3),x.is_closed,[round(v) for v in x.coords[0]],[round(v) for v in x.coords[-1]]) for x in L[:6]]); json.dump([np.round(shapely.get_coordinates(x.simplify(60))).astype(int).tolist() for x in L if x.length>3000],open(D+'costa_colombia.json','w'))
