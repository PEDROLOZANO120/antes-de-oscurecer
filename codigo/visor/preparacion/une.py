# Une las alturas en la malla del visor. Para Manabi: al norte de y=10 010 000 manda el relieve de Esmeraldas, que llega hasta Cojimies
import numpy as np,json
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; F={'esm':[('esm',-9e9,9e9)],'man':[('esm',10010010,9e9),('mann',9912510,10010010),('mans',-9e9,9912510)]}
for k,(x0,y1,W,H) in G.items():
    for u,pre,ini,tp in((5,'hf_{}_5','255','uint8'),(20,'hf_{}_20','255','uint8'),(80,'hf_{}_80','255','uint8'),('z','fab_{}','0','float32')):
        o=np.full((H,W),int(ini),tp)
        for n,ya,yb in F[k]:
            m=json.load(open(f'../datos/cop_{n}.json')); a=np.load('datos/'+pre.format(n)+'.npy',mmap_mode='r'); c=int(round((m['x0']-x0)/30)); r=int(round((y1-m['y1'])/30)); r0,r1=max(0,r,int(np.ceil((y1-min(yb,y1))/30))),min(H,r+a.shape[0],int((y1-max(ya,y1-30*H))/30)); c0,c1=max(0,c),min(W,c+a.shape[1])
            if r1>r0: o[r0:r1,c0:c1]=a[r0-r:r1-r,c0-c:c1-c]
        if u=='z': o=np.clip(np.round(o*10),-300,32000).astype('int16'); np.save(f'datos/zf_{k}.npy',o)
        else:
            v=np.load(f'datos/f{u}_{k}.npy') if u==5 else None; np.save(f'datos/f{u}_{k}.npy',o)
            if v is not None: print(k,'celdas que cambian',int((v!=o).sum()),'filas',np.where((v!=o).any(1))[0][[0,-1]] if (v!=o).any() else '')
