# ¿Que senal del terreno separa mejor los lugares inundados del resto del canton? Por casa, contra 80 lugares reportados
import numpy as np,json,pickle,pandas as pd
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; R=json.load(open('datos/reportes.json',encoding='utf8')); PT=pickle.load(open('datos/puntos.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb')); cp=np.array(['']+[p['c'] for p in P]+['']*86)
U=pd.read_pickle('../datos/unidades2.pkl'); E=pd.read_pickle('../datos/edif_final.pkl'); print(E.columns.tolist()); print(E[['hand','dr','hr']].describe().round(1).to_string())
nq=U.nq.values; nr=U.nr.values; nl=U.nl.values; S={}
for k,(x0,y1,W,H) in G.items():
    q=PT[k]; g=lambda f:np.load(f,mmap_mode='r')[:].ravel()[q['px']]; h5=g(f'datos/f5_{k}.npy').astype(int); h20=g(f'datos/f20_{k}.npy').astype(int); mg=g(f'datos/mag_{k}.npy'); par=g(f'datos/par_{k}.npy'); zf=g(f'datos/zf_{k}.npy')/10; u=q['u']
    S[k]=dict(x=q['px']%W,y=q['px']//W,p=q['p'],c=cp[par],s={'of':mg>=2,'h1':(h5<=10)&(mg!=1),'h3':(h5<=30)&(mg!=1),'h3 sin zona':h5<=30,'h20<=3':h20<=30,'nq>=1':nq[u]>=1,'nq>=2':nq[u]>=2,'nq3':nq[u]>=3,'nr':nr[u]>0,'of|h3':(mg>=2)|((h5<=30)&(mg!=1)),'of|h3|nq2':(mg>=2)|((h5<=30)&(mg!=1))|(nq[u]>=2),'of|nr|nq2':(mg>=2)|(nr[u]>0)|(nq[u]>=2),'costa<=4m':zf<=4})
L=[]
for k,(x0,y1,W,H) in G.items():
    s=S[k]; vis=set()
    for e in R:
        if e['que']!='Inundación' or (k=='esm')!=(e['c'][:2]=='08'): continue
        for n,x,y,cal,_ in e['sit']:
            if cal!='A' or (n,e['c']) in vis: continue
            vis.add((n,e['c'])); w=np.hypot(s['x']-(x-x0)/30,s['y']-(y1-(y+1e7))/30)<=10
            if w.sum()<5: continue
            c=s['c']==e['c']; pw=s['p'][w]; pc=s['p'][c]; L.append((k,n,e['c'],{a:((pw*v[w]).sum()/pw.sum(),(pc*v[c]).sum()/pc.sum()) for a,v in s['s'].items()}))
print(len(L))
for a in L[0][3]:
    A=np.array([l[3][a] for l in L]); print(a.ljust(12),'cerca del reporte %.0f %%'%(100*A[:,0].mean()),'canton %.0f %%'%(100*A[:,1].mean()),'razon %.1f'%(A[:,0].mean()/A[:,1].mean()),'lugares con >10 %% de su gente marcada: %d'%(A[:,0]>.1).sum(),'| esperable por azar: %.0f'%sum(l[3][a][1]>.1 for l in L))
