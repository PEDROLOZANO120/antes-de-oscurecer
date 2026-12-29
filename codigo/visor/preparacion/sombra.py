# Relieve sombreado por canton (gris 128 = plano), con los bordes desvanecidos, y uno chico de las dos provincias
import numpy as np,json,gzip,struct,sys,time,io; from PIL import Image; from scipy.ndimage import gaussian_filter,distance_transform_edt
F={n:(json.load(open(f'../datos/cop_{n}.json')),np.load(f'../datos/cop_{n}.npy',mmap_mode='r')) for n in('mann','mans','esm')}; t0=time.time()
def dem(x0,y1,w,h,s=1):                                       # w,h celdas de 30 m; s: una de cada s
    o=np.zeros((-(-h//s),-(-w//s)),'float32'); hay=np.zeros(o.shape,bool)
    for n,(m,a) in F.items():
        c=int(round((m['x0']-x0)/30)); r=int(round((y1-m['y1'])/30)); rr=np.arange(0,h,s); cc=np.arange(0,w,s); i=(rr>=r)&(rr<r+a.shape[0]); j=(cc>=c)&(cc<c+a.shape[1])
        if not i.any() or not j.any(): continue
        v=np.asarray(a[rr[i][0]-r:rr[i][-1]-r+1:s,cc[j][0]-c:cc[j][-1]-c+1:s]); q=np.ix_(np.where(i)[0],np.where(j)[0]); u=~hay[q]; k=o[q]; k[u]=v[u]; o[q]=k; hay[q]|=(v!=0)
    return o,hay
def cubre(x0,y1,w,h,s):
    X=x0+np.arange(0,w,s)*30; Y=y1-np.arange(0,h,s)*30; o=np.zeros((len(Y),len(X)),bool)
    for n,(m,a) in F.items(): o|=((Y<=m['y1'])&(Y>m['y1']-30*a.shape[0]))[:,None]&((X>=m['x0'])&(X<m['x0']+30*a.shape[1]))[None]
    return o
def sombra(z,res,ex):
    gy,gx=np.gradient(z,res); gx=-gx*ex; gy=gy*ex; n=np.sqrt(1+gx*gx+gy*gy); s=0
    for az,p in((315,.62),(255,.19),(15,.19)): a=np.radians(az); al=np.radians(42); s=s+p*((np.sin(a)*np.cos(al)*gx+np.cos(a)*np.cos(al)*gy+np.sin(al))/n)
    return s-np.sin(np.radians(42))
def imagen(x0,y1,w,h,res,ex,q,feather=.07):
    s=max(1,res//60); z,hay=dem(x0,y1,w,h,s); nada=~cubre(x0,y1,w,h,s); d,ii=distance_transform_edt(nada,return_indices=True) if nada.any() else (None,None); z=z[tuple(ii)] if nada.any() else z; lej=np.clip(distance_transform_edt(~nada)*s*30/9000,0,1) if nada.any() else np.ones_like(z);
    cero=z<=0
    if cero.any() and not cero.all():                         # un cero cuyo vecino con dato pasa de 150 m no es mar: falta el dato
        ii=distance_transform_edt(cero,return_distances=False,return_indices=True); vz=z[tuple(ii)]; malo=cero&(vz>150)
        if malo.any(): z=np.where(malo,vz,z); lej=lej*np.clip(distance_transform_edt(~malo)*s*30/1500,0,1)
    f=res//(30*s); H,W=(z.shape[0]//f)*f,(z.shape[1]//f)*f; mar=(z[:H,:W]<=0).reshape(H//f,f,W//f,f).mean((1,3)); z=z[:H,:W].reshape(H//f,f,W//f,f).mean((1,3)); v=sombra(gaussian_filter(z,.6),res,ex); v[mar>.5]=0; v=v*lej[:H,:W].reshape(H//f,f,W//f,f).mean((1,3))
    fy=np.clip(np.minimum(np.arange(len(v)),np.arange(len(v))[::-1])/(feather*len(v)),0,1); fx=np.clip(np.minimum(np.arange(v.shape[1]),np.arange(v.shape[1])[::-1])/(feather*v.shape[1]),0,1); v=v*(fy[:,None]*fx[None]); im=Image.fromarray(np.clip(128+v*230,0,255).astype('uint8')); b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return b.getvalue(),im.size
if __name__=='__main__':
    T=0; X={}
    for C in json.load(open('../datos/cantones.json',encoding='utf8')):
        c=C['c']; b=gzip.open(f'pag/datos/{c}.gz').read(); J=json.loads(b[4:4+struct.unpack('<I',b[:4])[0]]); gx,gy,w,h=J['g']; X0=J['x0']+gx; Y1=J['y0']+gy; W=max(w,int(h*1.35)); H=max(h,int(w*.8)); W=int(W*1.22); H=int(H*1.2); x0=X0-(W-w)//2*30; y1=Y1+(H-h)//2*30; res=30*max(2,int(np.ceil(max(W,H)*30/1150/30))); d,s=imagen(x0,y1,W,H,res,2.2,34); open(f'pag/som/{c}.webp','wb').write(d); X[c]=[int(x0),int(y1),int(res),s[0],s[1]]; T+=len(d); print(c,C['n'][:12],s,res,'m',round(len(d)/1e3),'KB','%.0f s'%(time.time()-t0),flush=True)
    d,s=imagen(505020,10166010,9390,12760,240,3.0,40,.02); open('pag/som/todo.webp','wb').write(d); X['todo']=[505020,10166010,240,s[0],s[1]]; json.dump(X,open('pag/som/som.json','w')); print('total MB',round(T/1e6,2),'todo',s,round(len(d)/1e3),'KB')
