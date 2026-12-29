# Corre las 31 pruebas de la pagina, de cuatro en cuatro. Unos cuatro minutos. Deja los detalles en la carpeta «tomas»
# Los grupos 6 a 9 usan lluvia inventada y no necesitan internet
import subprocess,sys,os,pathlib
from concurrent.futures import ThreadPoolExecutor
A=pathlib.Path(__file__).resolve().parent; os.makedirs('tomas',exist_ok=True); E=dict(os.environ,PYTHONIOENCODING='utf-8')
T=[[('autoria','archivo'),('probar','uso'),('probar2','papel'),('guardado','recarga')],[('probar2','marcar'),('probar2','noche'),('probar2','papel29'),('guardado','falla')],[('probar2','movil'),('probar2','oscuro'),('probar3','horas'),('guardado','dos')],[('mapas','limites'),('mapas','esmeraldas'),('mapas','manabi'),('probar3','red')],[('probar','repite'),('probar','todos')],[('fallas','noche'),('fallas','satelite'),('fallas','pronostico'),('fallas','firme')],[('fallas','botella'),('fallas','hoja'),('fallas','equipo'),('seguridad','guardado')],[('seguridad','copia'),('seguridad','programa'),('seguridad','sinred'),('seguridad','version')],[('seguridad','viejo')]]
if len(sys.argv)>1: T=[T[int(k)-1] for k in sys.argv[1:]]      # todas.py 4 corre solo el cuarto grupo
def una(x):
    r=subprocess.run([sys.executable,str(A/(x[0]+'.py')),x[1]],capture_output=True,text=True,encoding='utf-8',env=E,timeout=240); open(f'tomas/{x[0]}_{x[1]}.txt','w',encoding='utf8').write(r.stdout+r.stderr); u=[l for l in r.stdout.splitlines() if 'errores' in l]; bien=r.returncode==0 and 'FALLA' not in r.stdout and all('ninguno' in l for l in u); return x,bien,(r.stderr.strip().splitlines() or u or [''])[-1][:160]
mal=0
for t in T:
    with ThreadPoolExecutor(4) as ex:
        for x,b,d in ex.map(una,t): mal+=not b; print('bien ' if b else 'FALLA',*x,'' if b else d,flush=True)
print('Pruebas con falla:',mal); sys.exit(mal>0)
