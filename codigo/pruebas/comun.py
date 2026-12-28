# Que pagina se prueba: la de la variable ADO o, si no esta, la que acompana a este codigo
import os,pathlib
R=pathlib.Path(__file__).resolve().parents[2]; os.makedirs('tomas',exist_ok=True)
def pagina():
    if os.environ.get('ADO'): return os.environ['ADO']
    for n in('index.html','antes_de_oscurecer.html'):
        if (R/n).exists(): return (R/n).as_uri()
    raise SystemExit('No encuentro la pagina. Indique su direccion en la variable ADO.')
