# Datos finales por canton para el tablero (JSON comprimido): manzanas, gente, referencia, punto de encuentro, quebradas, nombres
import pandas as pd,numpy as np,geopandas as gpd,json,re,time,pickle,gzip,base64,unicodedata,sys
from scipy.spatial import cKDTree
from pyproj import Transformer
pd.options.future.infer_string=False
from rutas import BASE as W,DATOS as D,AQUI; t0=time.time()
T=Transformer.from_crs(4326,32717,always_xy=True); TI=Transformer.from_crs(32717,4326,always_xy=True)
src=open(AQUI+'armar.py',encoding='utf8').read(); exec(re.search(r"^CAN=.*$",src,re.M).group(0))
g=pd.read_pickle(D+'unidades.pkl'); b=pd.read_pickle(D+'edif_final.pkl')
b['G']=((b.ang>=20)&(b.H>=20))|((b.dm<=40)&(b.hm<=2))|((b.L>=2)&(b.Q>=2)); g['g1']=b.groupby('k').G.sum();
A=((g.g1/g.n>=.25)&(g.g1>=2))|(g.g1>=8); g['nv']=np.where(g.np==0,0,np.where(A,3,np.where(g.np>=2,2,1)))
# referencias con nombre (INEC) y puntos de encuentro
R=[]
for p in('08','13'):
    e=gpd.read_file(D+f'edif_p_{p}.gpkg',columns=['cod_otros','nom_edif']); e=e[e.nom_edif.notna()]; c=e.geometry.centroid; R.append(pd.DataFrame(dict(x=c.x.values,y=c.y.values,tipo=e.cod_otros.fillna('').values,nom=e.nom_edif.values)))
til=lambda w:TIL.get(w) or (re.sub('sion$','sión',re.sub('cion$','ción',w)) if len(w)>5 and w!='Foundation' else w)
R=pd.concat(R,ignore_index=True); TIL=dict(p.split(':') for p in '''Fortuaria:Portuaria Proanio:Proaño Quinionez:Quiñónez Quiniones:Quiñones Quinonez:Quiñónez Cabanias:Cabañas Cabania:Cabaña Estupinian:Estupiñán Pequenios:Pequeños Pequenio:Pequeño Pequeanios:Pequeños Ruminiahui:Rumiñahui Ruminiagui:Rumiñahui Rumuiniahui:Rumiñahui Cania:Caña Pazminio:Pazmiño Pasminio:Pazmiño Duenias:Dueñas Monsenior:Monseñor Peniafiel:Peñafiel Peniaherrera:Peñaherrera Caniarte:Cañarte Compania:Compañía Donia:Doña Patinio:Patiño Maranion:Marañón Seniores:Señores Rebanio:Rebaño Rebanios:Rebaños Ensenianza:Enseñanza Niauce:Ñauce Caniales:Cañales Quitenio:Quiteño Maniana:Mañana Caniar:Cañar Vinia:Viña Bolanios:Bolaños Panialera:Pañalera Panialeria:Pañalería Peniarrieta:Peñarrieta Pinias:Piñas Carrenio:Carreño Trivinio:Triviño Anios:Años Cobenia:Cobeña Rinion:Riñón Caniaveral:Cañaveral Esmeraldenia:Esmeraldeña Senial:Señal Ordonies:Ordóñez Ordoniez:Ordóñez Madronial:Madroñal Pinial:Piñal Montanio:Montaño Duenio:Dueño Penias:Peñas Retonio:Retoño Nuniez:Núñez Oniate:Oñate Disenio:Diseño Penion:Peñón Bricenio:Briceño Piniuela:Piñuela Canial:Cañal Muniooz:Muñoz Aniapa:Añapa Uminia:Umiña ninios:niños Capitania:Capitanía Guardiania:Guardianía Telefonia:Telefonía Ingenieria:Ingeniería Mecanico:Mecánico Mecanica:Mecánica Benitez:Benítez Cesar:César Dias:Días Principe:Príncipe Evagenlica:Evangélica Evangelistica:Evangelística Tamplo:Templo Eduacion:Educación Libreria:Librería Panaderia:Panadería Ferreteria:Ferretería Lavanderia:Lavandería Cafeteria:Cafetería Heladeria:Heladería Academico:Académico Academica:Académica Metodista:Metodista Biblica:Bíblica Biblico:Bíblico Bilingue:Bilingüe Clinico:Clínico Hidraulica:Hidráulica Linea:Línea Kilometro:Kilómetro Nino:Niño Senor:Señor Senora:Señora Arbol:Árbol Tunel:Túnel Pacifico:Pacífico Pacifica:Pacífica Sabado:Sábado Galapagos:Galápagos Ibarra:Ibarra Merida:Mérida Maritimo:Marítimo Maritima:Marítima Basilica:Basílica Farmaceutica:Farmacéutica Agricola:Agrícola Avicola:Avícola Bananera:Bananera Camaron:Camarón Mirador:Mirador Veronica:Verónica Monica:Mónica Angela:Ángela Damian:Damián German:Germán Ruben:Rubén Adrian:Adrián Fabian:Fabián Efrain:Efraín Raul:Raúl Moises:Moisés Aaron:Aarón Zacarias:Zacarías Elias:Elías Jeremias:Jeremías Isaias:Isaías Betlen:Betlén Gestion:Gestión Ninio:Niño Ninios:Niños Ninia:Niña Ninias:Niñas Seniora:Señora Senior:Señor Cedenio:Cedeño Penia:Peña Munioz:Muñoz Espania:España Montania:Montaña Banios:Baños Evangelica:Evangélica Evangelico:Evangélico Catolica:Católica Catolico:Católico Jesus:Jesús Maria:María Jose:José Educacion:Educación Basica:Básica Basico:Básico Apostolica:Apostólica Jehova:Jehová Pentecostes:Pentecostés Rio:Río Salon:Salón Corazon:Corazón Dia:Día Mision:Misión Manabi:Manabí Bolivar:Bolívar Union:Unión Jardin:Jardín Ramon:Ramón Simon:Simón Politica:Política Estacion:Estación Oracion:Oración Guarderia:Guardería Asociacion:Asociación Andres:Andrés Septimo:Séptimo Medico:Médico Medica:Médica Fabrica:Fábrica Roldos:Roldós Garcia:García Calderon:Calderón Angeles:Ángeles Angel:Ángel Colon:Colón Lopez:López Quininde:Quinindé Agustin:Agustín Concepcion:Concepción Clinica:Clínica Policia:Policía Republica:República Cristobal:Cristóbal Asis:Asís Lucia:Lucía Electrica:Eléctrica Alcivar:Alcívar Martin:Martín Direccion:Dirección Canton:Cantón Fatima:Fátima Ultimos:Últimos America:América Alegria:Alegría Publica:Pública Publico:Público Leon:León Salvacion:Salvación Abdon:Abdón Paraiso:Paraíso Solorzano:Solórzano Futbol:Fútbol Bahia:Bahía Suarez:Suárez Gonzalez:González Rodriguez:Rodríguez Hernandez:Hernández Martinez:Martínez Sanchez:Sánchez Perez:Pérez Velasquez:Velásquez Vasquez:Vásquez Dominguez:Domínguez Gomez:Gómez Jimenez:Jiménez Ramirez:Ramírez Gutierrez:Gutiérrez Alvarez:Álvarez Chavez:Chávez Belen:Belén Nazaret:Nazaret Bendicion:Bendición Congregacion:Congregación Comunion:Comunión Fundacion:Fundación Proteccion:Protección Atencion:Atención Recreacion:Recreación Accion:Acción Asuncion:Asunción Vision:Visión Bebe:Bebé Julian:Julián Tomas:Tomás Nicolas:Nicolás Joaquin:Joaquín Sebastian:Sebastián Benjamin:Benjamín Hector:Héctor Oscar:Óscar Ines:Inés Tecnico:Técnico Tecnica:Técnica Ecologico:Ecológico Turistico:Turístico Comite:Comité Balcon:Balcón Paramo:Páramo'''.split())
SIG={'UE','CDI','CNH','GAD','ECU','CNEL','IESS','EP','UPC','CIBV','CNT','II','III','IV','MIES','AA','CC','PAI','INFA'}
def lindo(s):
    s=re.sub(r'["“”´`]','',str(s)); s=re.sub(r'\s+',' ',s).strip(' \'.,-'); o=[]
    for i,w in enumerate(s.split(' ')):
        u=w.strip('".,()');
        if u in SIG or re.fullmatch(r'([A-Z]\.)+[A-Z]?\.?',w) or re.search(r'\d',w): o.append(w)
        elif i and w.lower() in('de','del','la','las','los','el','y','en','a','e','con','para'): o.append(w.lower())
        else: o.append(w[:1].upper()+w[1:].lower() if w[:1].isalpha() else w[:1]+w[1:2].upper()+w[2:].lower())
    return ' '.join(til(w) for w in o)[:58]
def arregla(v):
    v=str(v).strip()
    if 'Ã' in v:
        try: v=v.encode('cp1252').decode('utf8')
        except Exception: v=v.replace('Ã‘','Ñ')
    return lindo(v) if re.search(r'[A-ZÑÁÉÍÓÚ]{4,}',v) else v
R['nom']=R.nom.map(lindo); R=R[[len(s)>3 and not re.search(r'(?i)sin nombre|^s/?n$|^ningun',s) for s in R.nom]].reset_index(drop=True)
# peligro del sitio de cada referencia: el de la edificacion analizada mas cercana (<=25 m)
d,i=cKDTree(np.c_[b.x,b.y]).query(np.c_[R.x,R.y]); R['ok']=(d<=30)&(b.P.values[i]==0)&(b.R.values[i]==0)&(b.ang.values[i]<9)
esc=R.tipo.isin(['EDIFICIO EDUCACIONAL','TEMPLO RELIGIOSO','CASA COMUNAL'])|np.array([bool(re.search(r'(?i)coliseo|casa comunal|centro comunitario',s)) for s in R.nom]); mal=np.array([bool(re.search(r'(?i)inhabilit|destrui|abandon|cerrad|clausur|ex escuela|ex-escuela|sin funcion',s)) for s in R.nom])
E=R[esc&~mal&R.ok].reset_index(drop=True); TP={'EDIFICIO EDUCACIONAL':0,'TEMPLO RELIGIOSO':1,'CASA COMUNAL':2}; E['tp']=E.tipo.map(TP).fillna(2).astype(int); print('referencias',len(R),'| puntos de encuentro posibles',len(E),E.tp.value_counts().to_dict(),round(time.time()-t0,1),'s')
# raster de quebradas y rios (>=1,5 km2)
X0,Y1=505000.,10170000.; nx,ny=9200,12400; ras=np.zeros((ny,nx),bool); Ls=[]
for sal in('esmS','esmN','mann','mans'):
    z=np.load(D+f'caucec_{sal}.npz'); m=z['m']; ij=z['ij']; a=z['a']; x=m[0]+ij[:,1]*30+15; y=m[1]-ij[:,0]*30-15; k=a>=1.5; r=((Y1-y[k])/30).astype(int); c=((x[k]-X0)/30).astype(int); v=(r>0)&(c>0)&(r<ny-1)&(c<nx-1); r,c=r[v],c[v]
    for dr,dc in((0,0),(0,1),(1,0)): ras[r+dr,c+dc]=True
    Ls.append((ij,a,m))
def cruza(ax,ay,bx,by):
    n=60; o=np.zeros(len(ax),bool)
    for f in np.linspace(.04,.96,n): o|=ras[((Y1-(ay+(by-ay)*f))/30).astype(int),((ax+(bx-ax)*f-X0)/30).astype(int)]
    return o
g=g[g.index.str[:4].isin(CAN)].copy(); P=np.c_[g.px,g.py]; K=10; d,i=cKDTree(np.c_[E.x,E.y]).query(P,k=K); best=np.full(len(g),-1); bd=np.zeros(len(g)); bx=np.zeros(len(g),bool); lim=np.where(g.urb,1500,4000)
for k in range(K):
    ex,ey=E.x.values[i[:,k]],E.y.values[i[:,k]]; cr=cruza(P[:,0],P[:,1],ex,ey); falta=(best<0)&(d[:,k]<=lim)&~cr; best[falta]=i[falta,k]; bd[falta]=d[falta,k]
f=(best<0)&(d[:,0]<=lim); best[f]=i[f,0]; bd[f]=d[f,0]; bx[f]=True; g['ep'],g['ed'],g['ex']=best,bd.round(0),bx
mk=g.nv>=1; print('con punto de encuentro',round(100*(g.ep>=0).mean()),'% | marcadas sin punto:',int((mk&(g.ep<0)).sum()),'| marcadas que cruzan agua:',int((mk&g.ex).sum()),'de',int(mk.sum()),'| distancia mediana',g.ed[mk&(g.ep>=0)].median(),round(time.time()-t0,1),'s')
d,i=cKDTree(np.c_[R.x,R.y]).query(P); g['rf'],g['rd']=np.where(d<=np.where(g.urb,600,3000),i,-1),d.round(0)
# nombres OSM
O=json.load(open(D+'osm_esmeraldas.json',encoding='utf8'))+json.load(open(D+'osm_manabi.json',encoding='utf8')); O=pd.DataFrame(O).drop_duplicates(['n','lat','lon']); limpiaO=O.n.map(lambda v:len(re.findall(r'[A-Za-zÁÉÍÓÚÑáéíóúñü]',str(v)))>=3 and not re.fullmatch(r'(?i)\s*(s\s*/?\s*n|sin nombre|ninguno|barrio|calle|plantel educativo|escuela|iglesia|casa comunal|cancha)\s*',str(v))); O=O[limpiaO].reset_index(drop=True); O['n']=O.n.map(arregla); O['x'],O['y']=T.transform(O.lon.values,O.lat.values)
d,i=cKDTree(P).query(np.c_[O.x,O.y]); O['c']=np.where(d<=2500,g.index.str[:4].values[i],''); O=O[O.c!='']
d,i=cKDTree(np.c_[O.x,O.y]).query(P); g['ob'],g['od']=np.where(d<=np.where(g.urb,900,3000),i,-1),d.round(0)
print('sin ninguna referencia:',int(((g.rf<0)&(g.ob<0)&mk).sum()),'de',int(mk.sum())); g.to_pickle(D+'unidades2.pkl'); E.to_pickle(D+'encuentro.pkl'); R.to_pickle(D+'refs.pkl'); O.to_pickle(D+'osm.pkl'); pickle.dump(Ls,open(D+'cauces_l.pkl','wb')); print('listo',round(time.time()-t0,1),'s')
print(g[mk].groupby(['c','nv']).e_pers.sum().unstack().astype(int).T.to_string())
