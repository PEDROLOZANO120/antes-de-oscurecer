# Por bloque: puntos donde puede haber inundacion (el mapa oficial del MAG no dice "sin susceptibilidad"), y que orbitas lo cubren entero
import pickle,json,numpy as np,pyproj,collections
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
G={'esm':(575010,10166010),'man':(505020,10045020)}; L=json.load(open('datos/bloques.json')); S=json.load(open('datos/s1_todo.json')); t=pyproj.Transformer.from_crs(32717,4326,always_xy=True); O={}; tot=0
P=collections.defaultdict(lambda:collections.defaultdict(list))
for f,o,s,bb,geo,u in S:
    if f>='2024-08': P[o][f[:10]].append(Polygon(geo))
for b,m,_ in L:
    B=pickle.load(open(f'bloques/{b}.pkl','rb')); k,j,i=b.split('_'); j,i=int(j),int(i); mg=np.load(f'datos/mag_{k}.npy',mmap_mode='r')[j*1000:j*1000+B['h'],i*1000:i*1000+B['w']]; c=np.array(mg).ravel()[B['f']]
    q=c!=1; n=int((c>=2).sum()); km=n*9e-4
    if km<2: print('fuera',b,round(km,1)); continue
    f=B['f'][q]; r,co=f//B['w'],f%B['w']; x0,y1=G[k]; y0a=int(max(0,r.min()-2)); x0a=int(max(0,co.min()-2)); h=int(min(B['h'],r.max()+3)-y0a); w=int(min(B['w'],co.max()+3)-x0a)
    X=x0+30*(i*1000+x0a); Y=y1-30*(j*1000+y0a); e=[t.transform(a,c_) for a,c_ in((X,Y),(X+30*w,Y),(X+30*w,Y-30*h),(X,Y-30*h))]; caja=Polygon(e)
    # solo la parte con zona cuenta para la cobertura: muestra de puntos
    from shapely import points,contains
    ix=np.random.default_rng(1).choice(len(f),min(300,len(f)),replace=False); lo,la=t.transform(x0+30*(i*1000+co[ix])+15,y1-30*(j*1000+r[ix])-15); pt=points(lo,la); cub={}
    for o,D in P.items():
        v=[contains(unary_union(g),pt).mean() for d,g in sorted(D.items())[-14:]]
        if np.median(v)>.5: cub[o]=round(float(np.median(v)),2)
    O[b]=dict(z=f.astype('int32'),v=(j*1000+y0a,i*1000+x0a,h,w),e=e,cub=cub,cl=c[q].astype('uint8'),par=B['par'][q]); tot+=len(f)
    print(b,'zona km2',round(len(f)*9e-4),'mag',round(km),'ventana',h,w,cub)
pickle.dump(O,open('datos/zona.pkl','wb')); print(len(O),'bloques',round(tot*9e-4),'km2')
