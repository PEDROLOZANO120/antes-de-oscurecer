# Une los bloques por canton: agua por fecha (km2, gente y casas a menos de 62 m), anos con agua, y lo que el radar puede ver
import pickle,json,numpy as np,collections,zlib,time,sys
G={'esm':(575010,10166010,7050,5710),'man':(505020,10045020,5750,8710)}; Z=pickle.load(open('datos/zona.pkl','rb')); P=pickle.load(open('datos/parroquias.pkl','rb')); PT=pickle.load(open('datos/puntos.pkl','rb')); CN=json.load(open('../datos/cantones.json',encoding='utf8')); cp=np.array([0]+[int(p['c']) for p in P]+[0]*86); t0=time.time()
DISCO=[(a,b) for a in range(-2,3) for b in range(-2,3) if (a*a+b*b)*900<=62*62]
A2={b:pickle.load(open(f'datos/bl/a2_{b}.pkl','rb')) for b in Z}; par={k:np.load(f'datos/par_{k}.npy',mmap_mode='r') for k in G}
def global_px(b):
    k,j,i=b.split('_'); W=G[k][2]; bw=A2[b]['bw']; z=Z[b]['z']; return (z//bw+int(j)*1000)*W+(z%bw)+int(i)*1000
GP={b:global_px(b) for b in Z}; O={}; pc={k:cp[par[k][:].ravel()[PT[k]['px']]] for k in G}
for C in CN:
    c=int(C['c']); k='esm' if c<1000 else 'man'; W=G[k][2]; bl=[];
    for b in Z:
        if b[:3]!=k: continue
        q=np.where(cp[Z[b]['par']]==c)[0]
        if len(q): bl.append((b,q))
    px=np.concatenate([GP[b][q] for b,q in bl]); od=np.argsort(px); px=px[od]; n=len(px); ju=lambda f:np.concatenate([f(b)[q] for b,q in bl])[od]; un=lambda z,m:np.unpackbits(np.frombuffer(z,'uint8'),count=m)
    cl=ju(lambda b:Z[b]['cl']); pr=ju(lambda b:Z[b]['par']); hab=ju(lambda b:un(A2[b]['hab'].tobytes(),A2[b]['m'])).astype(bool); ve=ju(lambda b:un(A2[b]['ve'].tobytes(),A2[b]['m'])).astype(bool)
    K=sorted({x for b,_ in bl for x in A2[b]['X']}-{('2026-05-31',18)}); q=PT[k]; m=pc[k]==c; bp=q['px'][m]; bg=q['p'][m]; bo=np.argsort(bp); bp=bp[bo]; bg=bg[bo]; D=[]; F={}
    vb=ve&~hab
    for x in K:
        f=np.zeros(n,bool); s=np.zeros(n,bool); a=0; ho=''; FF=[];SS=[]
        for b,qq in bl:
            y=A2[b]['X'].get(x); mm=A2[b]['m']
            if y is None: FF.append(np.zeros(len(qq),'uint8')); SS.append(np.zeros(len(qq),'uint8')); continue
            ho=y[0]; FF.append(un(zlib.decompress(y[1]),mm)[qq]); SS.append(un(zlib.decompress(y[2]),mm)[qq])
        f=np.concatenate(FF)[od].astype(bool); s=np.concatenate(SS)[od].astype(bool); cv=(s&vb).sum()/max(1,vb.sum())
        if cv<.6: continue
        w=px[f]; pe=ca=0
        if len(w): e=np.unique((w[:,None]+np.array([r*W+cc for r,cc in DISCO])[None]).ravel()); z=np.isin(bp,e); pe=float(bg[z].sum()); ca=int(z.sum())
        D.append((x[0],x[1],ho,round(float(cv),3),round(float(f.sum()*9e-4),2),round(pe),ca)); F[x]=np.packbits(f)
    O[C['c']]=dict(k=k,px=px,cl=cl,par=pr,hab=np.packbits(hab),ve=np.packbits(ve),D=D,F=F,n=n)
    i=n*9e-4; sus=(cl>=2); print(C['c'],C['n'][:13].ljust(13),'zona %.0f km2'%i,'oficial %.0f'%(sus.sum()*9e-4),'radar puede ver %.0f %%'%(100*(vb&sus).sum()/max(1,(sus&~hab).sum())),'fechas',len(D),'desde sep:',sum(d[0]>='2026-09' for d in D),'maximo',max((d for d in D if d[0]>='2026-09' and d[3]>=.9),key=lambda d:d[4],default=None),'%.0f s'%(time.time()-t0),flush=True)
pickle.dump(O,open('datos/canton.pkl','wb'))
