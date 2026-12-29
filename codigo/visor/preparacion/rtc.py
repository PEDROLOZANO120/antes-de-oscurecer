# Radar Sentinel-1 RTC (Planetary Computer): recorte de un valle en la malla propia de 30 m, en decimas de dB con promedio 3x3
import requests,numpy as np,rasterio,json,os,time,threading
from rasterio.vrt import WarpedVRT
from rasterio.transform import Affine
from rasterio.enums import Resampling
from scipy.ndimage import uniform_filter
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
API='https://planetarycomputer.microsoft.com/api'; web=requests.Session(); web.mount('https://',HTTPAdapter(max_retries=Retry(total=6,backoff_factor=2,status_forcelist=[429,500,502,503,504],allowed_methods=None),pool_maxsize=8))
ORI={'esm':(575010,10166010),'man':(505020,10045020)}
_t=[None,0]; _l=threading.Lock()
def llave():
    with _l:
        if time.time()-_t[1]>1500: r=web.get(API+'/sas/v1/token/sentinel-1-rtc',timeout=60); r.raise_for_status(); _t[0]=r.json()['token']; _t[1]=time.time()
        return _t[0]
def busca(caja,a,b):
    r=web.post(API+'/stac/v1/search',json={'collections':['sentinel-1-rtc'],'bbox':caja,'datetime':f'{a}T00:00:00Z/{b}T23:59:59Z','limit':500},timeout=90); r.raise_for_status(); G={}
    for e in r.json()['features']:
        if 'vv' in e['assets']: G.setdefault((e['properties']['datetime'][:10],e['properties'].get('sat:relative_orbit')),[]).append((e['properties']['datetime'],e['assets']['vv']['href']))
    return {k:sorted(v) for k,v in sorted(G.items())}
def recorta(prov,x,y,w,h,esc,nivel=0):
    """x,y: columna y fila de la malla; devuelve decimas de dB (int16) y -32768 donde no hay imagen"""
    x0,y1=ORI[prov]; T=Affine(30,0,x0+30*x,0,-30,y1-30*y); o=np.full((h,w),np.nan,'float32')
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=4,GDAL_HTTP_RETRY_DELAY=2,GDAL_HTTP_TIMEOUT=60,VSI_CACHE=True,GDAL_CACHEMAX=64):
        for _,u in esc:
            for i in range(3):
                try:
                    with rasterio.open(f'/vsicurl/{u}?{llave()}',overview_level=nivel) as d, WarpedVRT(d,crs='EPSG:32717',transform=T,width=w,height=h,resampling=Resampling.average if nivel==0 else Resampling.bilinear,src_nodata=d.nodata,nodata=np.nan) as v: a=v.read(1)
                    break
                except rasterio.errors.RasterioError:
                    if i==2: raise
                    time.sleep(3)
            a[~(a>0)]=np.nan; o=np.where(np.isnan(o),a,o)
    ok=np.isfinite(o);
    if not ok.any(): return None
    s=np.round(100*np.log10(uniform_filter(np.where(ok,o,np.nanmedian(o)),3))).astype('int16'); s[~ok]=-32768; return s
