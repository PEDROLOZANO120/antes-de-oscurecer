# Todas las pasadas Sentinel-1 RTC sobre las dos provincias, por mes
from rtc import *; import concurrent.futures as cf,calendar
C=[-81.1,-1.98,-78.45,1.5]; M=[(y,m) for y in range(2014,2027) for m in range(1,13) if (y,m)>=(2014,10)]
def mes(q):
    y,m=q; F=[]
    for a,b in((1,10),(11,20),(21,calendar.monthrange(y,m)[1])):
        r=web.post(API+'/stac/v1/search',json={'collections':['sentinel-1-rtc'],'bbox':C,'datetime':f'{y}-{m:02d}-{a:02d}T00:00:00Z/{y}-{m:02d}-{b:02d}T23:59:59Z','limit':500},timeout=90); r.raise_for_status()
        F+=[(e['properties']['datetime'][:19],e['properties'].get('sat:relative_orbit'),e['properties'].get('platform','')[-2:],[round(v,3) for v in e['bbox']],e['geometry']['coordinates'][0],e['assets']['vv']['href']) for e in r.json()['features'] if 'vv' in e['assets']]
    return F
with cf.ThreadPoolExecutor(6) as x: L=[e for F in x.map(mes,M) for e in F]
json.dump(L,open('datos/s1_todo.json','w')); import collections; print(len(L)); print(collections.Counter(e[1] for e in L)); c=collections.defaultdict(set)
for e in L: c[(e[0][:4],e[1])].add(e[0][:10])
for o in sorted({e[1] for e in L}): print(o,{y:len(c[(str(y),o)]) for y in range(2014,2027)})
