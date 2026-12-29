# Mapa oficial del MAG (2024) en piezas de 45 km sobre la malla de 30 m de cada provincia; solo piezas con tierra
import requests,io,numpy as np,time,os,concurrent.futures as cf,json
from PIL import Image
W='https://balcon.mag.gob.ec/tematicas/E25k/wms'; T='E25k:ma000_susceptibilidad_inundaciones_2024'; n=1500
G={'esm':(575010,10166010,7050,5710)}
A=[(k,i,j,x0+i*n*30,y1-j*n*30) for k,(x0,y1,w,h) in G.items() for j in range(-(-h//n)) for i in range(-(-w//n))]
def u(a):
    k,i,j,x,y=a; f=f'mag/{k}_{i}_{j}.png'
    if os.path.exists(f): return a,'ya'
    for z in range(3):
        try:
            r=requests.get(W,params=dict(service='WMS',version='1.1.1',request='GetMap',layers=T,styles='',srs='EPSG:32717',bbox=f'{x},{y-n*30},{x+n*30},{y}',width=n,height=n,format='image/png',transparent='true',format_options='antialiasing:off'),timeout=150)
            if r.headers.get('content-type')=='image/png': open(f,'wb').write(r.content); return a,len(r.content)
        except Exception as e: pass
        time.sleep(3)
    return a,'FALLO'
t=time.time(); print(len(A),flush=True)
with cf.ThreadPoolExecutor(3) as x:
    for a,z in x.map(u,A): print(a[:3],z,'%.0f s'%(time.time()-t),flush=True)
print('fin')
