# Barrios y sectores con nombre desde OpenStreetMap (Overpass), por zona
import requests,json,time,sys
from rutas import DATOS as W
Z={'esmeraldas':(0.55,-80.10,1.05,-79.55),'manabi':(-1.95,-81.10,0.45,-79.40)}
n=sys.argv[1]; b=','.join(map(str,Z[n]))
q=f'''[out:json][timeout:60];(node["place"~"neighbourhood|suburb|quarter|village|hamlet|town|city|locality"]["name"]({b});way["place"~"neighbourhood|suburb|quarter"]["name"]({b});relation["place"~"neighbourhood|suburb|quarter"]["name"]({b});way["landuse"="residential"]["name"]({b}););out center tags;'''
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        r=requests.post(u,data={'data':q},timeout=70,headers={'User-Agent':'consulta-academica/1.0'}); r.raise_for_status(); j=r.json(); break
    except Exception as e: print(u.split('/')[2],type(e).__name__,str(e)[:90],flush=True); j=None
if j:
    L=[dict(n=e['tags']['name'],t=e['tags'].get('place') or 'residential',lat=e.get('lat') or e['center']['lat'],lon=e.get('lon') or e['center']['lon']) for e in j['elements']]
    json.dump(L,open(W+f'osm_{n}.json','w',encoding='utf-8'),ensure_ascii=False); import collections; print(n,len(L),collections.Counter(x['t'] for x in L)); print([x['n'] for x in L if x['t'] in('neighbourhood','suburb','quarter','residential')][:60])
