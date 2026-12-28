# Tablas pequenas de la pagina: colores de la lluvia (cmap.json), noches de prueba (prueba.json) y noches_probadas.csv
import re,json,csv,pandas as pd
from rutas import DATOS as D,LLUVIA as L
s=open(L+'cmap.xml',encoding='utf-8').read(); s=s[s.find('title="Rain Rate"'):s.find('title="Snow Rate"')]; M=[]
for x in re.findall(r'<ColorMapEntry ([^>]*)/>',s):
    v=re.search(r'sourceValue="\[([^,]+),([^)]+)\)"',x)
    if not v or 'transparent="true"' in x: continue
    lo,hi=v.groups(); lo=0. if 'INF' in lo else float(lo); hi=lo if 'INF' in hi else float(hi); M.append([*map(int,re.search(r'rgb="([\d,]+)"',x).group(1).split(',')),round((lo+hi)/2,3)])
json.dump(M,open(D+'cmap.json','w'))
r=pd.read_pickle(L+'regla_op.pkl'); r['sitio']=r.sitio.replace({'Quininde':'Quinindé','Puerto Lopez':'Puerto López'}); S=list(dict.fromkeys(r.sitio)); n=lambda x:0 if round(x)==0 else round(x)
P=[[S.index(q.sitio),q.noche[5:],n(q.op),round(q.mx2,1),n(q.nmm),int(q.m)] for q in r.itertuples()]; json.dump(dict(s=S,p=P),open(D+'prueba.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
def dice(h,v): return 'Salir' if (h>=30 and v>=15) or h>=150 else 'Preparar' if v>=15 or (h>=30 and v>=8) or h>=100 else 'Vigilar'
k=lambda x:f'{x+0:.1f}'.replace('-0.0','0.0').replace('.',',')
with open(D+'noches_probadas.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['Lugar','Noche del','Lluvia de 72 horas a las 16:00 (mm)','Lluvia esperada de 18:00 a 08:00 (mm)','Qué decía la regla','Lluvia que cayó esa noche, satélite (mm)','Mayor lluvia en 3 horas esa noche (mm)','Muertes'])
    for q in r.sort_values(['sitio','noche']).itertuples(): w.writerow([q.sitio,f'{q.d:%d/%m/%Y}',k(q.op),k(q.mx2),dice(q.op,q.mx2),k(q.nmm),k(q.m3),int(q.m)])
print('colores',len(M),'noches',len(P),'sitios',len(S))
