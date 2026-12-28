# Lluvia IMERG (NASA) cada 30 min desde las imagenes publicas de GIBS -> mm/h por celda de 0,1 grados
import sys,os,io,re,time,numpy as np,pandas as pd,requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from rutas import LLUVIA as W
a,b,out=sys.argv[1:4]                      # UTC
B=(-81.2,-2.0,-78.8,1.5); NX,NY=24,35      # celdas exactas de 0,1
if not os.path.exists(W+'cmap.xml'): open(W+'cmap.xml','wb').write(requests.get('https://gibs.earthdata.nasa.gov/colormaps/v1.3/GPM_Precipitation_Rate.xml',timeout=60).content)
s=open(W+'cmap.xml',encoding='utf-8').read(); s=s[s.find('title="Rain Rate"'):s.find('title="Snow Rate"')]
M={}
for x in re.findall(r'<ColorMapEntry ([^>]*)/>',s):
    c=tuple(map(int,re.search(r'rgb="([\d,]+)"',x).group(1).split(','))); v=re.search(r'sourceValue="\[([^,]+),([^)]+)\)"',x)
    if not v: continue
    lo,hi=v.groups(); lo=0. if 'INF' in lo else float(lo); hi=lo if 'INF' in hi else float(hi); M[c]=0. if 'transparent="true"' in x else (lo+hi)/2
S=requests.Session()
def una(t):
    u=f"https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=IMERG_Precipitation_Rate_30min&STYLES=&FORMAT=image/png&TRANSPARENT=TRUE&SRS=EPSG:4326&BBOX={B[0]},{B[1]},{B[2]},{B[3]}&WIDTH={NX}&HEIGHT={NY}&TIME={t:%Y-%m-%dT%H:%M:%SZ}"
    for k in range(4):
        try:
            r=S.get(u,timeout=20); r.raise_for_status(); im=np.array(Image.open(io.BytesIO(r.content)).convert('RGBA')); break
        except Exception as e:
            if k==3: return t,None
            time.sleep(1.5*(k+1))
    v=np.zeros((NY,NX),'float32'); raros=0
    for i in range(NY):
        for j in range(NX):
            p=im[i,j]
            if p[3]==0: continue
            c=tuple(int(q) for q in p[:3])
            if c in M: v[i,j]=M[c]
            else: raros+=1; v[i,j]=np.nan
    return t,(v,raros)
T=pd.date_range(a,b,freq='30min'); t0=time.time()
with ThreadPoolExecutor(5) as ex: R=list(ex.map(una,T))
A=np.stack([r[1][0] if r[1] else np.full((NY,NX),np.nan,'float32') for r in R])
np.savez_compressed(W+out,t=T.values,mmh=A); print(out,A.shape,'fallidas',sum(r[1] is None for r in R),'colores no reconocidos',sum(r[1][1] for r in R if r[1]),round(time.time()-t0),'s')
