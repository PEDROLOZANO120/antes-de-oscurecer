# Igual que hand.py pero con el relieve sin arboles ni casas
import numpy as np,json,sys,time; from scipy.ndimage import gaussian_filter; from flujo import inunda,acumula,cama,hand8
n=sys.argv[1]; t=time.time(); m=json.load(open(f'../datos/cop_{n}.json')); mar=np.load(f'../datos/cop_{n}.npy',mmap_mode='r')[:]<=0; z=np.maximum(np.load(f'datos/fab_{n}.npy'),0.01).astype('float32'); z=gaussian_filter(z,.7,output='float32'); z[mar]=0; sh=z.shape
par,orden,f=inunda(z); del f; A=acumula(par,orden); z=z.ravel()
for u in(5,20,80):
    U=u/9e-4; r=cama(par,orden,A,z,U); H=hand8(par,orden,A,z,r,U); H[mar.ravel()]=255; np.save(f'datos/hf_{n}_{u}.npy',H.reshape(sh)); print(n,u,'%.0f s'%(time.time()-t),'km2 con <=1,2,3,5 m',[round((H<=q).sum()*9e-4) for q in(10,20,30,50)],flush=True); del r,H
np.save(f'datos/acuf_{n}.npy',np.minimum(np.round(10*np.log2(np.maximum(A*9e-4,1e-3)/1.0)+1),255).clip(0).astype('uint8').reshape(sh))
