# FABDEM en la misma malla de 30 m (UTM 17S) de los relieves anteriores, y diferencia con el de Copernicus en las casas
import numpy as np,json,rasterio,glob,pickle; from rasterio.warp import reproject,Resampling; from rasterio.transform import Affine
for n in('esm','mann','mans'):
    m=json.load(open(f'../datos/cop_{n}.json')); o=np.zeros((m['n'],m['m']),'float32')
    for f in sorted(glob.glob('fab/*.tif')):
        with rasterio.open(f) as d:
            t=np.full(o.shape,-9999,'float32'); reproject(rasterio.band(d,1),t,src_nodata=d.nodata,dst_nodata=-9999,dst_transform=Affine(30,0,m['x0'],0,-30,m['y1']),dst_crs='EPSG:32717',resampling=Resampling.bilinear); k=t>-9000; o[k]=t[k]; del t,k
    np.save(f'datos/fab_{n}.npy',o); c=np.load(f'../datos/cop_{n}.npy',mmap_mode='r')[:]; z=(c>0)&(o!=0); print(n,o.shape,'diferencia Copernicus - sin arboles: media %.1f m, p10 %.1f, p90 %.1f'%(np.mean((c-o)[z]),*np.percentile((c-o)[z][::50],[10,90])))
