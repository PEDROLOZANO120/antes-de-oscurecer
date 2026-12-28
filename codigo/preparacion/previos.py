# Sectores que el COE, el municipio o la SNGR ya nombraron (diciembre de 2026) y albergues publicados
TA='https://www.teleamazonas.com/actualidad/noticias/ecuador/esmeraldas-coe-dispone-evacuacion-obligatoria-familias-zonas-alto-riesgo-deslizamientos-136983/'
SV='https://www.gestionderiesgos.gob.ec/wp-content/uploads/2026/12/Informe-de-Situacion-Lluvias-El-Nino-No-13-Canton-San-Vicente-05082026-al-17122026-16h00-.pdf'
N170='https://www.gestionderiesgos.gob.ec/wp-content/uploads/2026/12/SitRep_No_170_Lluvias_29082026_al_27122026_19h30.pdf'
E6='https://www.gestionderiesgos.gob.ec/wp-content/uploads/2026/12/SitRep_No_6_Lluvias_Esmeraldas_24122026_al_27122026_15h27-1.pdf'
PV='https://www.eluniverso.com/comunidad/ecuador/municipio-de-portoviejo-pide-la-evacuacion-inmediata-de-familias-en-tres-sectores-por-riesgo-de-deslizamientos-nota/'
AT='https://www.extra.ec/noticia/ecuador/sube-17-cifra-fallecidos-lluvias-esmeraldas-atacames-171951.html'
MO='https://eluniverso.com/comunidad/ecuador/montecristi-evacua-familias-de-toalla-chica-por-riesgo-de-deslizamiento-nota/'
SU='https://www.eldiario.ec/manabi/evacuar-astillero-bahia-de-caraquez-lluvia-18122026/'
# canton, nombre, lat, lon, radio m, tipo, ya se movio (1/0), que dijo la fuente, enlace
PRE=[('0801','Coquito Alto',.9875,-79.6585,250,'ladera',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','Lucha de los Pobres',.9192,-79.6977,300,'ladera',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','Winchele',.8927,-79.6644,400,'ladera',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','San Martín de Porres',.9626,-79.6594,220,'ladera',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','Las Orquídeas (ladera)',.9164,-79.6827,250,'ladera',1,'Evacuación obligatoria del COE; 9 muertos el 25 dic. No se halló el punto exacto del deslizamiento: está marcada la ladera vecina, en Las Acacias',TA),
('0801','Santas Vainas y San Pedro',.9657,-79.6619,250,'ladera',1,'Evacuación obligatoria del COE; 3 muertos el 25 dic',TA),
('0801','La Propicia 1 y 2',.9245,-79.6600,300,'inundación',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','La Tolita 1',.9214,-79.6835,200,'inundación',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0801','Isla Luis Vargas Torres',.9560,-79.6465,480,'inundación',0,'Evacuación obligatoria del COE, 26 dic',TA),
('0806','Súa',.8600,-79.8755,400,'ladera',1,'4 muertos el 25 dic',E6),
('1301','San Pablo',-1.0454,-80.4382,300,'ladera',0,'Nombrado en riesgo por el municipio, dic',PV),
('1308','15 de Septiembre',-.9636,-80.7305,250,'ladera',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1308','8 de Enero',-.9558,-80.7223,150,'riesgo',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1308','4 de Noviembre',-.9566,-80.7247,150,'riesgo',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1308','5 de Junio',-.9582,-80.7282,150,'riesgo',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1308','La Ensenadita',-.9528,-80.7211,150,'riesgo',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1308','San Juan',-.9968,-80.7607,400,'riesgo',0,'Nombrado en riesgo, 16 dic','https://www.extra.ec/noticia/ecuador/lluvias-manabi-zonas-manta-portoviejo-vigilancia-170998.html'),
('1322','El Tillal',-.5718,-80.3730,900,'quebrada',1,'Dos aluviones, 5 y 18 dic',SV),
('1322','El Bálsamo',-.5888,-80.3385,900,'quebrada',1,'Aluvión, 5 y 18 dic',SV),
('1322','Rancho Rojo',-.5824,-80.4044,400,'quebrada',1,'Aluvión, 5 y 18 dic',SV),
('1322','Los Tres Ceibos',-.59199,-80.40488,160,'ladera',1,'Deslizamientos mortales, 27 nov y 18 dic',SV),
('1309','Toalla Chica',-1.0698,-80.6675,400,'ladera',0,'El municipio evacuó familias, dic',MO),
('1312','Sosote',-.9577,-80.4635,500,'quebrada',1,'1 muerto el 5 dic',N170),
('1306','El Jurón',-1.2830,-80.7066,900,'quebrada',1,'1 muerto el 25 nov',N170)]
FALTA={'0801':['El Embudo','El Regocijo','San Jorge Alto','Colinas del Sol','Tercer Piso','Aire Libre','Achilube','Nuevo Tábule','Pines','La Tolita 2','Pianguapí'],
'0806':['Buen Samaritano','Nuevo Amanecer','Flor de Azalea'],'1301':['Miraflores Alto (calle Chimborazo)','Los Altares','La Libertad 2','La Piñonada','Lomas de los Vientos'],
'1322':['La Pega'],'1312':['Quebrada Papayita','Divino Niño'],'1314':['Barrio Astillero (Bahía)']}
FFAL={'0801':TA,'0806':AT,'1301':PV,'1322':SV,'1314':SU}
ALB={'0801':[('UE Margarita Cortés','183 personas alojadas el 27 dic'),('Luis Vargas Torres','122 alojadas el 27 dic'),('Consuelo Benavides','48 alojadas el 27 dic'),('Tabiazo','25 alojadas el 27 dic'),('María Belén','4 alojadas el 27 dic')],
'0806':[('UE Atacames','240 alojadas el 27 dic')],'1301':[('Coliseo La California','cupo para unas 250; 97 alojadas el 23 dic'),('Los Arenales (Crucita)','75 familias, estaba en preparación')],
'1308':[('Réplica Manta','cupo para 200'),('Geriátrico Urbirríos','cupo no publicado')],'1322':[('Mercado Municipal','236 alojadas el 27 dic')],'1314':[('PUCE Bahía','108 alojadas el 27 dic'),('ULEAM Bahía','35 alojadas el 27 dic')],'1309':[('Ciudad Alfaro','cupo para 300')]}
