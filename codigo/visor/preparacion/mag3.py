import numpy as np; from PIL import Image; import glob
G={'esm':(7050,5710,5,5),'man':(5750,8710,4,7)}; C=np.array([[225,225,225],[191,208,236],[91,123,185],[36,50,101]])
for k,(W,H,ni,nj) in G.items():
    o=np.zeros((H,W),'uint8')
    for i in range(ni):
        for j in range(nj):
            try: a=np.array(Image.open(f'mag/{k}_{i}_{j}.png').convert('RGBA')).astype('int32')
            except FileNotFoundError: continue
            y,x=j*1500,i*1500
            if y>=H or x>=W: continue
            q=((a[...,:3][:,:,None]-C)**2).sum(-1).argmin(-1).astype('uint8')+1; q[a[...,3]<100]=0; q=q[:H-y,:W-x]; o[y:y+q.shape[0],x:x+q.shape[1]]=q
    np.save(f'datos/mag_{k}.npy',o); par=np.load(f'datos/par_{k}.npy',mmap_mode='r'); z=par[:]>0; print(k,{n:round((o[z]==v).sum()*9e-4) for v,n in enumerate(['sin evaluar','sin','baja','media','alta'])})
