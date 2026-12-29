# Socavamiento: donde el rio se comio la orilla entre 1984 y 2021 (JRC: agua nueva junto a cauces) y cuanta gente vive cerca
import numpy as np,json,pickle,pyproj,time; from scipy.ndimage import distance_transform_edt,label,binary_dilation; import rasterio; from rasterio.warp import reproject,Resampling; from rasterio.transform import Affine
z=np.load('datos/jrc.npz'); tr=z['transitions']; oc=z['occurrence']; print({k:z[k].shape for k in z.files}); T0=Affine(.00025,0,-81.15,0,-.00025,1.5); PT=pickle.load(open('datos/puntos.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb'))
for k,(x0,y1,W,H) in {'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}.items():
    t=time.time(); o=np.zeros((H,W),'uint8'); reproject(tr,o,src_transform=T0,src_crs='EPSG:4326',dst_transform=Affine(30,0,x0,0,-30,y1),dst_crs='EPSG:32717',resampling=Resampling.nearest); np.save(f'datos/jrc_{k}.npy',o)
    par=np.load(f'datos/par_{k}.npy',mmap_mode='r')[:]; acu=np.load(f'datos/acu_{k}v.npy',mmap_mode='r')[:]   # 10*log2(km2)+1
    rio=acu>=10*np.log2(80)+1; cer=distance_transform_edt(~rio)*30<=600                                      # a menos de 600 m del eje de un rio de mas de 80 km2
    nue=np.isin(o,(2,5,7))&(par>0)&cer; per=np.isin(o,(3,6))&(par>0)&cer; L,n=label(nue,np.ones((3,3))); s=np.bincount(L.ravel()); nue&=(s[L]>=6); L,n=label(per,np.ones((3,3))); s=np.bincount(L.ravel()); per&=(s[L]>=6)
    np.save(f'datos/soc_{k}.npy',(nue*1+per*2).astype('uint8')); d=distance_transform_edt(~nue)*30; q=PT[k]; dd=d.ravel()[q['px']]; pp=par.ravel()[q['px']]; km=nue.sum()*9e-4
    print(k,'orilla comida km2 %.1f'%km,'orilla ganada %.1f'%(per.sum()*9e-4),'edificios a <=60,100,150 m',[int((dd<=v).sum()) for v in(60,100,150)],'personas',[round(float(q['p'][dd<=v].sum())) for v in(60,100,150)],'%.0f s'%(time.time()-t))
    c=np.array(['']+[p['c'] for p in P]+['']*86); r={}
    for a in np.unique(c[pp]): m=(c[pp]==a)&(dd<=100); r[a]=(round(float(nue[np.isin(par,np.where(c==a)[0])].sum()*9e-4),1),int(m.sum()),round(float(q['p'][m].sum())))
    print(r)
