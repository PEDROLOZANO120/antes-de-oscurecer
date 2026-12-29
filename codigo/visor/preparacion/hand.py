# Altura sobre el rio siguiendo el agua cuesta abajo, llevada a la malla del visor. hand.py nombre
import numpy as np,json,sys,time; from scipy.ndimage import gaussian_filter; from flujo import inunda,acumula,cama,hand8
n=sys.argv[1]; t=time.time(); W='../datos/'; m=json.load(open(W+f'cop_{n}.json')); z=np.maximum(np.load(W+f'cop_{n}.npy',mmap_mode='r'),0).astype('float32'); mar=z<=0; z=gaussian_filter(z,1.0,output='float32'); z[mar]=0; sh=z.shape
par,orden,f=inunda(z); del f; print(n,sh,'flujo %.0f s'%(time.time()-t),flush=True); A=acumula(par,orden); z=z.ravel()
for u in(5,20,80):
    U=u/9e-4; r=cama(par,orden,A,z,U); H=hand8(par,orden,A,z,r,U); H[mar.ravel()]=255; np.save(f'datos/hand_{n}_{u}.npy',H.reshape(sh)); print(u,'%.0f s'%(time.time()-t),'km2 con <=1,2,3,5 m',[round((H<=q).sum()*9e-4) for q in(10,20,30,50)],flush=True)
np.save(f'datos/acu_{n}.npy',np.minimum(np.round(10*np.log2(np.maximum(A*9e-4,1e-3)/1.0)+1),255).clip(0).astype('uint8').reshape(sh)); print('fin %.0f s'%(time.time()-t))
