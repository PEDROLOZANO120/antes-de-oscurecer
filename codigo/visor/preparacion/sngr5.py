# Eventos con lugar y fecha en los tres formatos que uso la SNGR desde agosto; y cuenta acumulada por canton en cada informe
import glob,re,json,collections,unicodedata,pickle,pandas as pd,datetime as dt
pl=lambda s:re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').upper()).strip()
C=json.load(open('../datos/cantones.json',encoding='utf8')); CN={pl(c['n']):c['c'] for c in C}; CN.update({'QUINNINDE':CN['QUININDE'],'24. DE MAYO':CN['24 DE MAYO'],'RIO VERDE':CN['RIOVERDE'],'JIPÍJAPA':CN['JIPIJAPA']}); NC={c['c']:c['n'] for c in C}
RU=re.compile(r'Secretar[ií]a Nacional$|^De Gesti[oó]n de Riesgos|Secretar[ií]a Nacional De Gesti|Direcci[oó]n de Monitoreo de Eventos|Fecha y [Hh]ora de publicaci|^/ P[aá]gina|^SitRep No')
TI=[('Deslizamiento',r'DESLIZ|DERRUMB|DESLAVE|MOVIMIENTO EN MASA|REPTACI'),('Aluvión',r'ALUVI|FLUJO DE LODO|FLUJOS?\b'),('Inundación',r'INUND|DESBORD|ANEGA|CRECIENTE|CRECID|INCREMENTO DE(L)? (NIVEL|CAUDAL)|TAPONAMIENTO'),('Erosión del río',r'SOCAV|EROSI'),('Hundimiento',r'HUNDIM|SUBSIDEN'),('Vendaval',r'VENDAVAL|VIENTO'),('Lluvias intensas',r'LLUVIA|COLAPS')]
def tipo(s):
    s=pl(s); return next((n for n,r in TI if re.search(r,s)),'Otro')
E={}; T=[]
AB=re.compile(r"(^|[\s,.(\-])(Av|Avda|Cdla|Ciudadela|Inun|Km|Sta|Sto|Gral|Gnral|Dr|Dra|Ing|Lic|Urb|Coop|Crnel|Cnel|Tnte|Prof|Mons|Esc|U\.?E|Mz|Prov|[A-ZÁÉÍÓÚÑ])$")
def junta_ab(se,tx):                                          # el lugar quedo cortado en una abreviatura (Av. Cdla. Km.) o con el parentesis abierto
    n=0
    while n<30 and tx and (AB.search(se.strip(' .')) or se.count('(')>se.count(')')):
        i=tx.find('. '); a,b=(tx[:i],tx[i+2:]) if i>=0 else (tx,'')
        if len(a)>400 or re.match(r'(Debido|Producto|Por |A causa|Como )',a): break
        se=se.rstrip(' .')+'. '+a; tx=b; n+=1
    return se,tx
def pon(c,pa,se,que,cuando,tx,imp,rep):
    se,tx=junta_ab(se,tx)
    pa=re.sub(r'\s*\((cab|cabecera)[^)]*\)?','',pa,flags=re.I).strip(' .-'); se=se.strip(' .-'); k=(c,pl(pa)[:14],pl(se)[:22],cuando[:10])
    if k not in E or E[k]['rep']<rep: E[k]=dict(c=c,parroquia=pa,sector=se,que=que,cuando=cuando,texto=tx[:700],imp=imp,rep=rep)
num=lambda a:int(re.sub(r'\D','',a.split(',')[0] if re.search(r',\d\d$',a) else a) or 0)
for f in sorted(glob.glob('../visor_sngr/txt/*')):
    if not re.search(r'Esmeraldas|Manab',f): continue
    t=open(f,encoding='utf8').read(); pub=t[:16].replace('T',' '); L=[re.sub(r'\s+',' ',x).strip() for x in t.replace('\f','\n').replace('⁠','').split('\n')]; L=[x for x in L if x and not RU.search(x)]; j='\n'.join(L); prov='13' if 'Manab' in f else '08'
    h=re.search(r'hasta el (\d{1,2})/(\d{1,2})/(20\d\d)[, ]+(\d{1,2}):(\d\d)',j); hasta=f'{h[3]}-{int(h[2]):02d}-{int(h[1]):02d} {int(h[4]):02d}:{h[5]}' if h else pub
    if abs((pd.Timestamp(hasta)-pd.Timestamp(pub)).days)>4: hasta=pub
    n0=len(E)
    for m in re.finditer(r'[•●] ?\n?(?:Manab[ií]|Esmeraldas) ?/ ?([^/]{3,30}?) ?/ ?([^/]{3,60}?) ?/ ?(.{2,220}?)\. (.*?)\n([A-ZÁÉÍÓÚ][^\n•]{3,40}?) ?• ?(20\d\d-\d\d-\d\d \d{1,2}:\d\d)((?:\n- ?\n?[\d.,]+ [^\n]+)*)',j,re.S):
        q=[re.sub(r'\s+',' ',x or '').strip() for x in m.groups()]; c=CN.get(pl(q[0]))
        if c and c[:2]==prov: pon(c,q[1],q[2],tipo(q[4]),q[5],q[3],{re.sub(r'[. ]+$','',b).lower():num(a) for a,b in re.findall(r'- ?\n?([\d.,]+) ([^\n]+)',m[7])},hasta)
    i=[m.start() for m in re.finditer(r'relevantes de los|relevantes en los|Detalle de eventos adversos',j)]
    if i and len(E)==n0:
        s=j[i[0]:]; c=None
        for b in re.split(r'\n(?=[•●])|\n(?=Cant[oó]n [A-ZÁÉÍÓÚ0-9])',s):
            m=re.match(r'Cant[oó]n ([^\n•]+)',b)
            if m: c=CN.get(pl(m[1])); b=b[m.end():].strip()
            b=re.sub(r'^[•●]\s*','',b); x=re.sub(r'\s*\n\s*',' ',b); d=re.search(r'(\d{1,2})/(\d{1,2})/(20\d\d)',x)
            if not d: continue
            y=re.split(r'(?:\. ?|(?<=[a-zé)]) )(?=(?:Debido|Producto|Por|Se |A causa|Como|Tras|En horas|El |La |Las |Desde|Durante|Ante|Fuertes)\b)',x,1); a=[z.strip() for z in y[0].split('/')]
            if a and pl(a[0]) in('ESMERALDAS','MANABI') and len(a)>3: a=a[1:]
            if prov=='13' and len(a)>=2 and pl(a[0]) in CN: c0=CN[pl(a[0])]; a=a[1:]
            else: c0=c
            if not c0 or c0[:2]!=prov or len(y)<2 or len(y[0])>260: continue
            try: q=dt.date(int(d[3]),int(d[2]),int(d[1])).isoformat()
            except ValueError: continue
            tx=re.split(r'\s-\s?(?=[\dA-Z])',y[1])[0]; imp={re.sub(r'[. ]+$','',z).lower():num(w) for w,z in re.findall(r'- ?(\d[\d.,]*) ([A-Za-zÁÉÍÓÚáéíóúñ ]{6,60})',y[1])}; pon(c0,a[0],' / '.join(a[1:]) if len(a)>1 else '',tipo(tx),q,tx,imp,hasta)
    # tabla acumulada: el total es la primera o la ultima cifra de la fila
    R={}; i=max(j.find('distribuidos de la siguiente'),0); U=[pl(x) for x in j[i:i+7000].split('\n')]
    for k in range(len(U)):
        n=U[k] if U[k] in CN else re.sub(r'^\d{1,2} ','',U[k])
        if n in CN and CN[n][:2]==prov and CN[n] not in R:
            v=[]; q=k+1
            while q<len(U) and re.fullmatch(r'(?:[-–—]|\d{1,3})(?: (?:[-–—]|\d{1,3}))*',U[q]): v+=[0 if x in'-–—' else int(x) for x in U[q].split()]; q+=1
            if len(v)>2: R[CN[n]]=v
    g=re.search(r'(?:registrado|registraron)[^\d]{0,40}(\d{1,3}) eventos',j); g=int(g[1]) if g else None; O=[]
    for modo in(0,1):                                    # el total va al final de la fila (0) o al principio (1); todas las filas tienen el mismo largo
        for l in range(3,13):
            Q={c:(v[l-1] if modo==0 else v[0]) for c,v in R.items() if len(v)>=l and ((modo==0 and sum(v[:l-1])==v[l-1]) or (modo==1 and sum(v[1:l])==v[0]))}; O.append((sum(Q.values())==g,len(Q),Q))
    R=max(O,key=lambda o:(o[0],o[1]))[2]
    T.append(dict(prov=prov,hasta=hasta,n=len(R),tot=sum(R.values()),dice=g,f=re.split(r'[\\/]',f)[-1][:60],**R))
json.dump(list(E.values()),open('datos/sngr_eventos.json','w',encoding='utf8'),ensure_ascii=False); T=pd.DataFrame(T).sort_values(['prov','hasta']); T.to_pickle('datos/sngr_tablas.pkl')
print('eventos',len(E),collections.Counter(e['que'] for e in E.values()).most_common()); print(sorted(collections.Counter((e['c'][:2],e['cuando'][:7]) for e in E.values()).items()))
b=T[T.tot==T.dice]; print('informes',len(T),'con tabla que cuadra',len(b)); print(b.groupby('prov').hasta.agg(['min','max','count']).to_string()); print(T[(T.tot!=T.dice)][['prov','hasta','n','tot','dice','f']].iloc[::4].to_string())
for e in list(E.values())[::25]: print(e['cuando'],NC[e['c']],'|',e['parroquia'],'|',e['sector'][:50],'|',e['que'],'|',e['texto'][:90],e['imp'])
