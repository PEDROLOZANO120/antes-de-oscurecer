# Relieve Copernicus GLO-30 en metros (EPSG:32717), 30 m, por zona. Lee por internet y guarda solo la matriz de calculo
import os,sys,time,json,numpy as np,rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1',GDAL_NUM_THREADS='2')
from rutas import DATOS as W
U='/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{a}_00_{b}_00_DEM/Copernicus_DSM_COG_10_{a}_00_{b}_00_DEM.tif'
nom,x0,y0,x1,y1=sys.argv[1],*map(float,sys.argv[2:6]); T=sys.argv[6].split(',')
n,m=int((y1-y0)/30),int((x1-x0)/30); Z=np.full((n,m),-9999,'float32'); tr=from_origin(x0,y1,30,30); t=time.time()
def lee(c):
    a,b=c.split(':')
    for k in range(3):
        try:
            with rasterio.open(U.format(a=a,b=b)) as r: return c,r.read(1),r.transform
        except Exception as e: err=str(e)[:120]; time.sleep(2)
    return c,None,err
with ThreadPoolExecutor(3) as ex:
    for c,z,tt in ex.map(lee,T):
        if z is None: print(c,'FALLO',tt); continue
        o=np.full((n,m),-9999,'float32'); reproject(z,o,src_transform=tt,src_crs='EPSG:4326',dst_transform=tr,dst_crs='EPSG:32717',src_nodata=None,dst_nodata=-9999,resampling=Resampling.bilinear); k=o>-9998; Z[k]=o[k]; print(c,z.shape,round(time.time()-t,1),'s',flush=True)
np.save(W+f'cop_{nom}.npy',Z); json.dump(dict(x0=x0,y1=y1,n=n,m=m),open(W+f'cop_{nom}.json','w')); print(nom,Z.shape,'sin dato %',round(100*(Z<-9998).mean(),2),'max',Z.max(),round(time.time()-t,1),'s')
