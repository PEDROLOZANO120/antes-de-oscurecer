# Exposicion a ladera con el relieve Copernicus (30 m) para cada edificacion, con y sin suavizado
import sys,json,time,numpy as np,pandas as pd,geopandas as gpd
pd.options.future.infer_string=False
from scipy.ndimage import gaussian_filter
from rutas import DATOS as W
nom,prov=sys.argv[1:3]; sg=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; t=time.time()
z=np.load(W+f'cop_{nom}.npy'); m=json.load(open(W+f'cop_{nom}.json')); z=np.maximum(z,0); z=gaussian_filter(z,sg).astype('float32')
gy,gx=np.gradient(z,30.); pen=np.degrees(np.arctan(np.hypot(gx,gy))).astype('float32'); del gx,gy
g=gpd.read_file(W+f'edif_p_{prov}.gpkg',columns=['man','loc','cod_otros','otros'])
g=g[(g.otros.fillna('')!='LOTE VACIO')&~g.cod_otros.fillna('').isin(['CAMPO DEPORTIVO','PARQUE','CEMENTERIO','PLAZA'])]
c=g.geometry.get_coordinates(); c=c[~c.index.duplicated()]; x,y=c.x.values,c.y.values; g=g.loc[c.index]
j=((x-m['x0'])/30).astype(int); i=((m['y1']-y)/30).astype(int); R=6; ok=(i>=R)&(j>=R)&(i<z.shape[0]-R)&(j<z.shape[1]-R)
g,i,j,x,y=g[ok],i[ok],j[ok],x[ok],y[ok]; z0=z[i,j]; n=len(g)
H=np.zeros(n,'float32'); ang=np.zeros(n,'float32'); pmax=pen[i,j].copy(); cae=np.zeros(n,'float32'); Hb=np.zeros(n,'float32')
for a in range(-5,6):
    for b in range(-5,6):
        d=30*np.hypot(a,b)
        if d==0 or d>150: continue
        dz=z[i+a,j+b]-z0
        if d<=125: H=np.maximum(H,dz); Hb=np.maximum(Hb,-dz)
        ang=np.maximum(ang,np.degrees(np.arctan2(dz,d)))
        if d<=65: pmax=np.maximum(pmax,pen[i+a,j+b]); cae=np.maximum(cae,np.degrees(np.arctan2(-dz,d)))
o=pd.DataFrame(dict(man=g.man.values,loc=g['loc'].values,x=x.round(1),y=y.round(1),z=z0.round(1),pend=pen[i,j].round(1),pmax=pmax.round(1),H=H.round(1),Hb=Hb.round(1),ang=ang.round(1),cae=cae.round(1)))
o.to_pickle(W+f'edif_cop_{nom}.pkl'); print(nom,n,round(time.time()-t,1),'s | pend',np.percentile(o.pend,[50,75,90,95,99]).round(1),'H',np.percentile(o.H,[50,75,90,95,99]).round(0),'ang',np.percentile(o.ang,[50,75,90,95,99]).round(1))
