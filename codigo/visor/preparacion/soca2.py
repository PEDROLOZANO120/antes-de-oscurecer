# Socavamiento sin embalses ni piscinas: manchas angostas de agua nueva pegadas a un rio, por encima de la marea
import numpy as np,json,pickle,time; from scipy.ndimage import distance_transform_edt,label,maximum,median,binary_dilation; from PIL import Image
PT=pickle.load(open('datos/puntos.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb')); c=np.array(['']+[p['c'] for p in P]+['']*86); D={'esm':['esm'],'man':['mann','mans']}
for k,(x0,y1,W,H) in {'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}.items():
    t=time.time(); o=np.load(f'datos/jrc_{k}.npy',mmap_mode='r')[:]; par=np.load(f'datos/par_{k}.npy',mmap_mode='r')[:]; acu=np.load(f'datos/acu_{k}v.npy',mmap_mode='r')[:]; rio=acu>=10*np.log2(80)+1
    zz=np.zeros((H,W),'float32')
    for n in D[k]:
        m=json.load(open(f'../datos/cop_{n}.json')); a=np.load(f'../datos/cop_{n}.npy',mmap_mode='r'); cc=int(round((m['x0']-x0)/30)); r=int(round((y1-m['y1'])/30)); r0,r1=max(0,r),min(H,r+a.shape[0]); c0,c1=max(0,cc),min(W,cc+a.shape[1]); zz[r0:r1,c0:c1]=np.maximum(a[r0-r:r1-r,c0-cc:c1-cc],0)
    np.save(f'datos/z_{k}.npy',np.minimum(np.round(zz),32000).astype('int16'))
    cer=distance_transform_edt(~rio)*30<=500; per=np.isin(o,(1,)); toca=binary_dilation(per,np.ones((3,3)),2); s={}
    for nm,cl in(('nue',(2,5,7)),('gan',(3,6))):
        a=np.isin(o,cl)&(par>0)&cer; L,n=label(a,np.ones((3,3))); ix=np.arange(1,n+1); ar=np.bincount(L.ravel(),minlength=n+1)[1:]; an=maximum(distance_transform_edt(np.pad(a,1))[1:-1,1:-1],L,ix); al=median(zz,L,ix); to=maximum(toca|rio,L,ix); ok=np.r_[False,(ar>=6)&(an<=6)&(ar<=1500)&(al>=5)&(to>0)]; s[nm]=ok[L]; print(k,nm,n,'manchas; quedan',int(ok.sum()),'km2 %.1f'%(s[nm].sum()*9e-4))
    np.save(f'datos/soc_{k}.npy',(s['nue']*1+s['gan']*2).astype('uint8')); d=distance_transform_edt(~s['nue'])*30; q=PT[k]; dd=d.ravel()[q['px']]; pp=par.ravel()[q['px']]; r={}
    for a in np.unique(c[pp]):
        if a: m=(c[pp]==a)&(dd<=100); r[str(a)]=(round(float(s['nue'][np.isin(par,np.where(c==a)[0])].sum()*9e-4),2),int(m.sum()),round(float(q['p'][m].sum())))
    print(r,'%.0f s'%(time.time()-t))
    if k=='esm':
        y,x=int((10166010-10040000)/30),int((655000-575010)/30); v=np.s_[y-900:y+900,x-700:x+700]; im=np.dstack([np.clip(zz[v]*2,0,200).astype('uint8')]*3); im[per[v]]=(40,90,200); im[s['nue'][v]]=(255,60,40); im[s['gan'][v]]=(60,220,90); Image.fromarray(im).save('fotos/soca_quininde.png')
