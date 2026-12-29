# Quita embalses del socavamiento: agua permanente ancha (mas de 700 m) tierra adentro y sus orillas
import numpy as np,pickle; from scipy.ndimage import distance_transform_edt,label,maximum,minimum
PT=pickle.load(open('datos/puntos.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb')); c=np.array(['']+[p['c'] for p in P]+['']*86); cn={}
for k in('esm','man'):
    o=np.load(f'datos/jrc_{k}.npy',mmap_mode='r')[:]; s=np.load(f'datos/soc_{k}.npy'); par=np.load(f'datos/par_{k}.npy',mmap_mode='r')[:]; z=np.load(f'datos/z_{k}.npy',mmap_mode='r')[:]
    ag=np.isin(o,(1,2,4,5,7,8)); L,n=label(ag,np.ones((3,3))); ix=np.arange(1,n+1); ar=np.bincount(L.ravel(),minlength=n+1)[1:]; g=np.where(ar>800)[0]+1; an=maximum(distance_transform_edt(ag),L,g); mar=minimum(par,L,g)   # par 0 = toca el mar o sale del area
    al=[np.median(z[L==i]) for i in g]; emb=[i for i,a,h in zip(g,an,al) if a>12 and h>12]; print(k,'embalses:',[(int(ar[i-1]*9e-4),round(float(an[list(g).index(i)]))) for i in emb]); E=np.isin(L,emb); cerca=distance_transform_edt(~E)*30<=900 if E.any() else np.zeros_like(E); s[cerca]=0; np.save(f'datos/soc2_{k}.npy',s)
    d=distance_transform_edt(s!=1)*30; q=PT[k]; dd=d.ravel()[q['px']]; pp=par.ravel()[q['px']]
    for a in np.unique(c[pp]):
        if a: m=(c[pp]==a)&(dd<=100); cn[str(a)]=(round(float((s==1)[np.isin(par,np.where(c==a)[0])].sum()*9e-4),2),int(m.sum()),round(float(q['p'][m].sum())))
print({k:v for k,v in cn.items() if v[0]>.05})
