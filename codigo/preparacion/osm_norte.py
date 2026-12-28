# Completa los nombres del norte de Esmeraldas (San Lorenzo, Eloy Alfaro, Quininde y Rioverde), que quedan fuera del primer recorte
import requests,json,time
from rutas import DATOS as D
q='[out:json][timeout:50];node["place"~"^(city|town|village|suburb|quarter|neighbourhood|residential|hamlet|locality)$"]["name"](-0.05,-79.75,1.50,-78.45);out body;'
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        t=time.time(); r=requests.post(u,data={'data':q},timeout=50,headers={'User-Agent':'consulta-academica/1.0'}); print(u,r.status_code,len(r.content),round(time.time()-t,1)); r.raise_for_status(); e=r.json()['elements']; break
    except Exception as x: print(u,type(x).__name__,str(x)[:120])
o=[dict(n=x['tags']['name'],t=x['tags']['place'],lat=x['lat'],lon=x['lon']) for x in e]; a=json.load(open(D+'osm_esmeraldas.json',encoding='utf8')); v={(x['n'],round(x['lat'],4),round(x['lon'],4)) for x in a}; n=[x for x in o if (x['n'],round(x['lat'],4),round(x['lon'],4)) not in v]; print(len(o),'nuevos',len(n),[x['n'] for x in n if x['t'] in('town','city')]); json.dump(a+n,open(D+'osm_esmeraldas.json','w',encoding='utf8'),ensure_ascii=False)
