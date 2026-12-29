# Vias principales de OpenStreetMap (troncales, primarias, secundarias y terciarias) en las dos provincias
import requests,json,time,concurrent.futures as cf
S=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']
C=[(-1.98,-81.1,-1.2,-79.4),(-1.2,-81.1,-0.4,-79.3),(-0.4,-80.6,0.2,-79.2),(0.2,-80.2,0.75,-79.0),(0.75,-80.2,1.5,-78.45)]
def una(k):
    a,b,c,d=C[k]; q=f'[out:json][timeout:90];way["highway"~"^(motorway|trunk|primary|secondary|tertiary)(_link)?$"]({a},{b},{c},{d});out tags geom;'
    for i in range(6):
        try:
            r=requests.post(S[(k+i)%3],data={'data':q},headers={'User-Agent':'visor-academico/1.0'},timeout=100)
            if r.status_code==200 and r.text.startswith('{'): return r.json()['elements']
        except Exception as e: pass
        time.sleep(4+3*i)
    return None
with cf.ThreadPoolExecutor(3) as x: R=list(x.map(una,range(len(C))))
print([None if r is None else len(r) for r in R]); D={e['id']:e for r in R if r for e in r}; json.dump(list(D.values()),open('datos/vias.json','w')); import collections; print(len(D),collections.Counter(e['tags']['highway'] for e in D.values()))
