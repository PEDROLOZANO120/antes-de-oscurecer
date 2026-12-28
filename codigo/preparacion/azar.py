# Si los «Salir» de cada lugar se hubieran repartido al azar entre sus noches, ¿cuantas noches con muertos habria acertado?
# Probabilidad exacta: en cada lugar es una hipergeometrica, y los lugares se suman
import csv,sys,os
from math import comb
f=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','noches_probadas.csv')
G={}
for r in csv.DictReader(open(f,encoding='utf-8-sig'),delimiter=';'): G.setdefault(r['Lugar'],[]).append((r['Qué decía la regla']=='Salir',int(r['Muertes'])>0))
P=[1.]; real=tot=0; media=0.
for v in G.values():
    n=len(v); s=sum(a for a,_ in v); m=sum(b for _,b in v); real+=sum(a and b for a,b in v); tot+=m; media+=s*m/n
    h=[comb(m,k)*comb(n-m,s-k)/comb(n,s) if 0<=s-k<=n-m else 0. for k in range(m+1)]; Q=[0.]*(len(P)+m)
    for i,p in enumerate(P):
        for k,q in enumerate(h): Q[i+k]+=p*q
    P=Q
p=sum(P[real:]); print(f'La regla acierta {real} de {tot} noches con muertos. Al azar acertaria {media:.2f} en promedio, y {real} o mas una vez de cada {1/p:,.0f} (probabilidad {p:.2e})')
