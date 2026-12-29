# Lluvia y pronostico inventados, para probar la pagina sin internet y con fallas a pedido
import io,json,re,random,datetime as dt,urllib.parse
from PIL import Image
EC=dt.timezone(dt.timedelta(hours=-5)); UTC=dt.timezone.utc
MOD={'ecmwf_ifs025':'ec','ecmwf_aifs025_single':'ai'}
class Falso:
    # mm: lluvia por hora que marca el satelite; ec, ai, otros: por hora en cada modelo, un numero o una funcion de la hora (None: ese modelo no llega)
    # falla: parte de las imagenes que no llega; atraso: horas del satelite; cuelga: el satelite no contesta nunca
    # om: bien, caido, html, texto, absurdo o corto; ver: respuesta de version.json; color: color de todas las imagenes
    def __init__(s,ahora,mm=0.,ec=0.,ai=0.,otros=0.,falla=0.,atraso=6,xml=True,om='bien',color=None,cuelga=False,ver=None,seed=3):
        s.n=dt.datetime.fromisoformat(ahora).replace(tzinfo=EC); s.mm,s.ec,s.ai,s.otros,s.falla,s.atraso,s.xml,s.om,s.color,s.cuelga,s.ver=mm,ec,ai,otros,falla,atraso,xml,om,color,cuelga,ver
        s.r=random.Random(seed); s.pedidos=[]; s.fuera=[]; s.cab=[]; s.cm=None
    def imagen(s,t):
        mm=s.mm(t) if callable(s.mm) else s.mm; c=s.color or (min(s.cm,key=lambda q:abs(q[3]-mm)) if mm>0 else None)
        im=Image.new('RGBA',(24,35),(0,0,0,0) if c is None else tuple(c[:3])+(255,)); b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
    def instala(s,g):
        H={'access-control-allow-origin':'*'}
        def ruta(r):
            u=r.request.url
            if u.startswith(('file:','data:','blob:')) or re.match(r'http://(localhost|127\.0\.0\.1)[:/]',u): return r.continue_()
            s.pedidos.append(u); s.cab.append(r.request.headers); q=urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)
            if u.startswith('https://gibs.earthdata.nasa.gov/'):
                if s.cuelga: return
                if u.endswith('.xml'):
                    if not s.xml: return r.fulfill(status=503,headers=H,body='')
                    f=(s.n-dt.timedelta(hours=s.atraso)).astimezone(UTC); f=f.replace(minute=30 if f.minute>=30 else 0,second=0,microsecond=0)
                    return r.fulfill(status=200,headers=H,content_type='application/xml',body=f'<Domain>{f-dt.timedelta(days=9):%Y-%m-%dT%H:%M:%SZ}/{f:%Y-%m-%dT%H:%M:%SZ}/PT30M</Domain>')
                if s.r.random()<s.falla: return r.fulfill(status=500,headers=H,body='')
                if s.cm is None: s.cm=g.evaluate('()=>CMAP')
                return r.fulfill(status=200,headers=H,content_type='image/png',body=s.imagen(dt.datetime.strptime(q['TIME'][0],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC).astimezone(EC)))
            if re.match(r'https://(previous-runs-)?api\.open-meteo\.com/',u):
                if s.om=='caido': return r.fulfill(status=502,headers=H,body='<html>error</html>')
                if s.om=='html': return r.fulfill(status=200,headers=H,content_type='text/html',body='<script>window.mal=1</script>')
                n=len(q['latitude'][0].split(',')); d0=s.n.replace(hour=0,minute=0,second=0,microsecond=0)
                if 'start_date' in q: a,b=(dt.datetime.fromisoformat(q[k][0]).replace(tzinfo=EC) for k in('start_date','end_date')); T=[a+dt.timedelta(hours=h) for h in range(int((b-a).total_seconds()//3600)+24)]
                else: T=[d0+dt.timedelta(hours=h) for h in range(-24*int(q.get('past_days',['0'])[0]),24*int(q.get('forecast_days',['7'])[0]))]
                V=lambda v:[None if v is None else v(t) if callable(v) else v for t in T]
                if s.om=='texto': V=lambda v:['<img src=x onerror=window.mal=1>']*len(T)
                if s.om=='absurdo': V=lambda v:[-5 if i%2 else 1e6 for i in range(len(T))]
                h={'time':[f'{t:%Y-%m-%dT%H:%M}' for t in T]}
                suf='_previous_day1' if 'previous_day1' in q['hourly'][0] else ''
                for a in q['models'][0].split(','): h[f'precipitation{suf}_{a}']=V(getattr(s,MOD.get(a,'otros')))
                L=[{'hourly':h}]*n
                if s.om=='corto': L=L[:-1]
                return r.fulfill(status=200,headers=H,content_type='application/json',body=json.dumps(L if n>1 else L[0] if L else {}))
            if u.endswith('/antes-de-oscurecer/version.json'): return r.fulfill(status=200 if s.ver else 404,headers=H,content_type='application/json',body=s.ver or '')
            s.fuera.append(u); return r.abort()
        g.route('**/*',ruta)
