# Recorta las cuatro teselas JRC a la caja de las dos provincias (1/4000 de grado = 27,8 m)
import rasterio,numpy as np,time,concurrent.futures as cf,os
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIPLEX='YES',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1',VSI_CACHE='TRUE')
B='https://storage.googleapis.com/global-surface-water/downloads2021/'; X0,Y0,X1,Y1=-81.15,-2.0,-78.4,1.5; R=4000
W,H=round((X1-X0)*R),round((Y1-Y0)*R)
def una(a):
    c,t=a
    with rasterio.open(f'/vsicurl/{B}{c}/{c}_{t}v1_4_2021.tif') as d:
        b=d.bounds; x0,x1=max(X0,b.left),min(X1,b.right); y0,y1=max(Y0,b.bottom),min(Y1,b.top)
        w=from_bounds(x0,y0,x1,y1,d.transform).round_offsets().round_lengths(); return c,round((x0-X0)*R),round((Y1-y1)*R),d.read(1,window=w)
t0=time.time(); O={c:np.full((H,W),255,'uint8') for c in('transitions','occurrence','change')}
with cf.ThreadPoolExecutor(6) as x:
    for c,i,j,a in x.map(una,[(c,t) for c in O for t in('90W_0N','90W_10N','80W_0N','80W_10N')]): O[c][j:j+a.shape[0],i:i+a.shape[1]]=a; print(c,a.shape,i,j,'%.0f s'%(time.time()-t0),flush=True)
np.savez_compressed('datos/jrc.npz',**O); print({c:dict(zip(*[v.tolist() for v in np.unique(a,return_counts=True)])) if c=='transitions' else '' for c,a in O.items()},os.path.getsize('datos/jrc.npz')/1e6,'MB')
