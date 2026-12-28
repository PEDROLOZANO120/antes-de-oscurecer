# Recorta el marco del INEC a una provincia: manzanas, localidades y puntos de edificacion
import sys,time,geopandas as gpd,pandas as pd
pd.options.future.infer_string=False
from rutas import MGN as SRC,DATOS
prov,capa=sys.argv[1:3]; out=DATOS+f'{capa}_{prov}.gpkg'
BB={'08':(560000,9995000,800000,10170000),'13':(500000,9770000,730000,10030000)}[prov]
t=time.time()
cols={'man_a':['man'],'loc_p':['loc','n_loc','principal'],'edif_p':['man','loc','cod_otros','nom_edif','otros'],'aream_a':['zon','parroq','nom_aman'],'sec_a':['sec','parroquia']}[capa]
fld={'man_a':'man','loc_p':'loc','edif_p':None,'aream_a':'parroq','sec_a':'sec'}[capa]
g=gpd.read_file(SRC,layer=capa,bbox=BB,columns=cols)
print(capa,'bbox',len(g),round(time.time()-t,1),flush=True)
if fld: g=g[g[fld].fillna('').str.startswith(prov)]
else: g=g[g['man'].fillna('').str.startswith(prov)|g['loc'].fillna('').str.startswith(prov)]
g=g.to_crs(32717); g.to_file(out,layer=capa,driver='GPKG'); print(prov,capa,len(g),round(time.time()-t,1),flush=True)
