# Arma la tabla de las 700 noches y compara reglas
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from eventos import serie,W
F=pd.read_pickle(W+'pron1.pkl'); mod=[c for c in F.columns if c not in('sitio','noche')]
S={'San Vicente':(-.58,-80.38),'Esmeraldas':(.95,-79.66),'Atacames':(.87,-79.85),'Muisne':(.61,-80.02),'Quininde':(.33,-79.47),'Pedernales':(.07,-80.05),'Jama':(-.20,-80.26),'Chone':(-.70,-80.09),'Portoviejo':(-1.05,-80.45),'Manta':(-.965,-80.72),'Jipijapa':(-1.283,-80.707),'Puerto Lopez':(-1.56,-80.81),'Nuevo Israel':(-.17,-79.33),'Sosote':(-.958,-80.465)}
EV={('San Vicente','2026-11-26'):2,('San Vicente','2026-12-04'):6,('San Vicente','2026-12-17'):21,('Sosote','2026-12-04'):1,('Nuevo Israel','2026-12-05'):5,('Manta','2026-12-17'):2,('Esmeraldas','2026-12-24'):14,('Atacames','2026-12-24'):4,('Jipijapa','2026-11-25'):1}
R=[]
for n,(la,lo) in S.items():
    s=serie(la,lo)
    for d in pd.date_range('2026-11-08','2026-12-27'):
        c=d+pd.Timedelta('16h'); g=lambda h,x=c:s[(s.index>x-pd.Timedelta(f'{h}h'))&(s.index<=x)].sum()
        no=s[(s.index>d+pd.Timedelta('18h'))&(s.index<=d+pd.Timedelta('32h'))]
        R.append(dict(sitio=n,noche=d.date().isoformat(),p72=g(72),p24=g(24),p7=g(168),p72L=g(66,d+pd.Timedelta('10h')),nmm=no.sum(),m3=no.rolling(6).sum().max()))
r=pd.DataFrame(R).merge(F,on=['sitio','noche']); r['mx']=r[mod].max(axis=1); r['med']=r[mod].median(axis=1); r['m']=[EV.get(k,0) for k in zip(r.sitio,r.noche)]; r.to_pickle(W+'regla.pkl')
print(r[r.m>0][['sitio','noche','m','p24','p72','p72L','p7','nmm','m3']+mod+['mx','med']].round(0).to_string())
N=r.sitio.nunique(); e=r.m>0; D=r.m.sum(); grande=r.nmm>=50; print('noches con >=50 mm:',int(grande.sum()),'de',len(r))
def rep(t,k): print(f"{t:44s} eventos {int((k&e).sum())}/{int(e.sum())} | muertos {int(r.m[k].sum())}/{D} | noches/50 por sitio: media {k.sum()/N:.1f} min {k.groupby(r.sitio).sum().min()} max {k.groupby(r.sitio).sum().max()} | noches >=50mm captadas {100*(k&grande).sum()/grande.sum():.0f}%")
for T in(40,50,60,80,100): rep(f'72h>={T}',r.p72>=T)
for T in(40,50,60): rep(f'72h>={T} con satelite atrasado 6 h',r.p72L>=T)
for T in(40,50,60):
    for f in(10,15,20): rep(f'72h>={T} y algun modelo>={f}',(r.p72>=T)&(r.mx>=f))
for f in(15,20,30): rep(f'solo algun modelo>={f}',r.mx>=f)
rep('72h>=50 o 7d>=150',(r.p72>=50)|(r.p7>=150)); rep('7d>=100',r.p7>=100); rep('7d>=100 y modelo>=10',(r.p7>=100)&(r.mx>=10)); rep('24h>=40 o 7d>=150',(r.p24>=40)|(r.p7>=150))
print('correlacion pronostico max vs lluvia de la noche',round(r.mx.corr(r.nmm,method='spearman'),2),'| mediana',round(r.med.corr(r.nmm,method='spearman'),2));
print('noches >=50mm: mediana del max pronosticado',r.mx[grande].median().round(1),'| resto',r.mx[~grande].median().round(1))
