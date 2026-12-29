# Carpetas de trabajo. Se cambian con variables de entorno, sin tocar los programas.
import os
AQUI=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
BASE=os.environ.get('ADO_TRABAJO','trabajo').replace('\\','/').rstrip('/')+'/'      # aqui queda todo lo que se descarga y se calcula
DATOS,LLUVIA,CENSO,ORIGINALES=(BASE+c+'/' for c in('datos','lluvia','censo','originales'))
for c in(DATOS,LLUVIA,CENSO,ORIGINALES): os.makedirs(c,exist_ok=True)
MGN=os.environ.get('ADO_MGN',ORIGINALES+'MGN26_sirgas.gpkg')                        # Marco Geoestadistico Nacional 2026, del INEC
PARROQUIAS=os.environ.get('ADO_PARROQUIAS',ORIGINALES+'LIMITE_PARROQUIAL_CONALI_CNE_2022.zip')    # limites del CONALI, con las parroquias urbanas del CNE
CANTONES=os.environ.get('ADO_CANTONES',ORIGINALES+'ORGANIZACION_TERRITORIAL_CANTONAL.shp')            # limites cantonales del CONALI, noviembre de 2024
PROVINCIAS=os.environ.get('ADO_PROVINCIAS',ORIGINALES+'LIMITE_PROVINCIAL_CONALI_CNE_2022.zip')
ESTACIONES=os.environ.get('ADO_ESTACIONES',ORIGINALES+'estaciones_*.json')          # lluvia horaria de las estaciones del INAMHI
