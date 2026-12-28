# Arma los datos del tablero: manzanas y localidades con peligro, gente, referencia y punto de encuentro
import pandas as pd,numpy as np,geopandas as gpd,json,re,time,pickle,unicodedata
from scipy.spatial import cKDTree
from pyproj import Transformer
pd.options.future.infer_string=False
from rutas import BASE as W,DATOS as D; t0=time.time()
T=Transformer.from_crs(4326,32717,always_xy=True); TI=Transformer.from_crs(32717,4326,always_xy=True)
CAN={'0801':'Esmeraldas','0802':'Eloy Alfaro','0803':'Muisne','0804':'Quinindé','0805':'San Lorenzo','0806':'Atacames','0807':'Rioverde','1301':'Portoviejo','1302':'Bolívar','1303':'Chone','1304':'El Carmen','1305':'Flavio Alfaro','1306':'Jipijapa','1307':'Junín','1308':'Manta','1309':'Montecristi','1310':'Paján','1311':'Pichincha','1312':'Rocafuerte','1313':'Santa Ana','1314':'Sucre','1315':'Tosagua','1316':'24 de Mayo','1317':'Pedernales','1318':'Olmedo','1319':'Puerto López','1320':'Jama','1321':'Jaramijó','1322':'San Vicente'}
b=pd.read_pickle(D+'edif_todo.pkl'); ur=b['man'].notna()&(b['man'].astype(str).str.len()==15); b['k']=b['man'].astype(object).where(ur,b['loc']).astype(str); b['urb']=ur; b=b[(b.k.str.len()==15)&b.k.str[:4].isin(CAN)].drop_duplicates(['x','y']).copy()
l=np.zeros(len(b),int); l[(b.ang>=9)&(b.H>=10)]=1; l[(b.ang>=13)&(b.H>=12)]=2; l[(b.ang>=17.5)&(b.H>=18)]=3; b['L']=l
q=np.zeros(len(b),int); q[(b.dm<=300)&(b.hm<=2.5)]=1; q[(b.dm<=150)&(b.hm<=3)]=2; q[(b.dm<=70)&(b.hm<=3)]=3; b['Q']=q
b['R']=((b.dr<=300)&(b.hr<=3)).astype(int); b['P']=np.maximum(b.L,b.Q)
for i in(1,2,3): b[f'L{i}']=b.L>=i; b[f'Q{i}']=b.Q>=i; b[f'P{i}']=b.P>=i
g=b.groupby('k').agg(n=('x','size'),urb=('urb','first'),x=('x','mean'),y=('y','mean'),**{f'{a}{i}':(f'{a}{i}','sum') for a in 'LQP' for i in(1,2,3)},R=('R','sum'))
def niv(a):
    v=np.zeros(len(g),int)
    for i in(1,2,3): v[((g[f'{a}{i}']/g.n>=.25)&(g[f'{a}{i}']>=2))|(g[f'{a}{i}']>=12)]=i
    return v
g['nl'],g['nq']=niv('L'),niv('Q'); g['np']=np.maximum(g.nl,g.nq); g['nr']=((g.R/g.n>=.25)&(g.R>=2)).astype(int)
nm=g.np.values; cas=np.select([nm==3,nm==2,nm==1],[g.P2,g.P2,g.P1],0); g['cas']=cas; g['fr']=cas/g.n     # casas marcadas (nivel 2 o mas; si la manzana es nivel 1, nivel 1)
m=b[b.P>=1].copy(); m['peso']=m.P; s=m.sort_values('P',ascending=False).groupby('k'); # posicion y severidad sobre las casas marcadas
mm=m.groupby('k').agg(ang=('ang',lambda v:np.percentile(v,80)),H=('H',lambda v:np.percentile(v,80)),dm=('dm','median'),am=('am','median')); g=g.join(mm)
top=m.merge(g[['np']].rename(columns={'np':'npk'}),left_on='k',right_index=True); top=top[top.P>=top.npk.clip(1,2)]; pos=top.groupby('k').agg(px=('x','median'),py=('y','median')); g=g.join(pos); g['px']=g.px.fillna(g.x); g['py']=g.py.fillna(g.y)
C=[]
for f in('censo_08b.csv','censo_13.csv'):
    c=pd.read_csv(W+'censo/'+f,sep=';',encoding='latin1',dtype={'REDCODE':str}); c['REDCODE']=c.REDCODE.str.strip()
    for k in c.columns[1:]: c[k]=pd.to_numeric(c[k],errors='coerce').fillna(0)
    S=lambda t,ks:sum((c[f'{t}_{k}'] for k in ks if f'{t}_{k}' in c.columns),pd.Series(0.,index=c.index))
    C.append(pd.DataFrame(dict(k=c.REDCODE,pers=S('t_6',range(1,23)),n5=S('t_6',[1,2]),m65=S('t_6',range(15,23)),anda=S('t_7',[3,4]),pared=S('t_2',range(1,9)),debil=S('t_2',[4,5,6,7,8]),sinauto=S('t_4',[2]),hog=S('t_4',[1,2]),sincel=S('t_5',[2]),cel=S('t_5',[1,2]))))
C=pd.concat(C).set_index('k'); g=g.join(C); g['c']=g.index.str[:4]; g['sincenso']=g.pers.isna(); g=g.fillna({k:0 for k in C.columns})
for k in('pers','n5','m65','anda','hog'): g['e_'+k]=(g[k]*g.fr).round(0)
fr=((g.n5+g.m65+g.anda)/g.pers.clip(lower=1)).clip(0,.6)/.6; de=(g.debil/g.pared.clip(lower=1)).clip(0,1); sa=(g.sinauto/g.hog.clip(lower=1)).clip(0,1)
sev=np.maximum(np.where(g.nl==g.np,(g.ang.fillna(0)-9).clip(0,16)/16,0),np.where(g.nq==g.np,(1-g.dm.clip(0,300)/300),0))
g['pt']=(g.np*100+50*sev+25*fr+15*de+10*sa+10*((g.nl>=2)&(g.nq>=2))).round(1)
print('unidades',len(g),'| con peligro',int((g.np>0).sum()),round(time.time()-t0,1),'s')
z=g[g.np>0]; r=z.groupby('c').agg(u3=('np',lambda v:(v==3).sum()),p3=('e_pers',lambda v:v[z.loc[v.index].np==3].sum()),p2=('e_pers',lambda v:v[z.loc[v.index].np==2].sum()),p1=('e_pers',lambda v:v[z.loc[v.index].np==1].sum())); r['pob']=g.groupby('c').pers.sum(); r['nom']=[CAN[c] for c in r.index]; r['%3']=(100*r.p3/r.pob).round(0); print(r.astype({k:int for k in('u3','p3','p2','p1','pob')}).to_string())
g.to_pickle(D+'unidades.pkl'); b.to_pickle(D+'edif_final.pkl')
