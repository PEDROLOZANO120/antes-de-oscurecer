# Pruebas del visor en Microsoft Edge. Uso: python probar_visor.py [caso ...]     Sin casos, corre todos. Unos cuatro minutos
# La carpeta del visor sale de la variable VISOR o, si no esta, de ../../../visor
import sys, os, re, time, json, threading, http.server, functools, pathlib
from playwright.sync_api import sync_playwright
W = pathlib.Path(os.environ.get('VISOR') or pathlib.Path(__file__).resolve().parents[3] / 'visor').resolve()
UNO = W / 'visor_manabi_esmeraldas.html'
os.makedirs('tomas', exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(W)))
threading.Thread(target=S.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{S.server_address[1]}/'
MAL = []
def dice(t, bien, d=''):
    print('bien ' if bien else 'FALLA', t, d, flush=True)
    if not bien: MAL.append(t)
def espera(g, x, seg=40):
    t = time.time()
    while time.time() - t < seg:
        try:
            if g.evaluate(x): return True
        except Exception: pass
        time.sleep(.1)
    return False
# lluvia inventada: siempre 1 mm por hora en los cuatro modelos
def lluvia(r):
    u = r.request.url; n = len(re.search(r'latitude=([^&]*)', u)[1].split(',')); M = re.search(r'models=([^&]*)', u)[1].replace('%2C', ',').split(',')
    d = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 5 * 3600)); t0 = time.mktime(time.strptime(d, '%Y-%m-%d')); T = [time.strftime('%Y-%m-%dT%H:00', time.localtime(t0 + h * 3600)) for h in range(192)]
    r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps([{'hourly': {'time': T, **{'precipitation_' + m: [1.0] * 192 for m in M}}}] * n))
def abre(b, u=None, red='inventada', errores=None, antes='', **k):
    x = b.new_context(**{'viewport': dict(width=1366, height=860), 'service_workers': 'block', **k})
    if red == 'inventada': x.route('https://api.open-meteo.com/**', lluvia)
    elif red == 'cae': x.route('https://api.open-meteo.com/**', lambda r: r.abort())
    elif callable(red): x.route('https://api.open-meteo.com/**', red)
    if antes: x.add_init_script(antes)
    g = x.new_page(); E = errores if errores is not None else []
    g.on('pageerror', lambda e: E.append('ERROR ' + str(e)[:300])); g.on('console', lambda m: E.append(m.text[:240]) if m.type == 'error' else None); g.on('dialog', lambda d: (E.append('DIALOGO ' + d.message[:80]), d.dismiss()))
    g.goto(u or U); g.listo = espera(g, 'window.LISTO===1'); return x, g, E
SEC = ['agua', 'lluvia', 'anios', 'amenazas', 'gente', 'reportes', 'parroquias', 'metodo', 'descargas']
RARO = re.compile(r'\b(NaN|undefined|null|Infinity|\[object)\b')

def cantones(b):
    'los 29 cantones abren, con todas sus partes y sin textos rotos'
    x, g, E = abre(b); espera(g, '!!LLU.r'); C = g.evaluate('CAN.map(c=>[c.c,c.n])'); dice('29 cantones en la lista', len(C) == 29); t0 = time.time(); peor = 0
    for c, n in C:
        t = time.time(); g.evaluate('c=>{elige(c)}', c); ok = espera(g, f"DAT.c==='{c}'&&$('#carga').hidden"); peor = max(peor, time.time() - t)
        T = g.evaluate("document.body.innerText"); r = RARO.findall(T); m = [s for s in SEC if not g.evaluate("s=>$('#'+s).innerText.trim().length>20", s)]
        g.evaluate("()=>{modoAgua('dia',maxT(DAT));modoAgua('dia',DAT.D.length-1);if(DAT.ny)modoAgua('anio');modoAgua('sube')}"); a = g.evaluate("[document.documentElement.scrollWidth,innerWidth]")
        # cada mapa tiene dibujo: mas de 20 colores distintos en una muestra
        v = g.evaluate("""()=>['m-agua','m-lluvia','m-gente'].map(i=>{const c=$('#'+i),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,s=new Set();for(let k=0;k<d.length;k+=4*997)s.add(d[k]<<16|d[k+1]<<8|d[k+2]);return s.size})""")
        if not ok or r or m or a[0] > a[1] or min(v) < 20: dice(f'{c} {n}', False, str([ok, r[:3], m, a, v]))
    dice('todos completos', True, f'el que más tardó: {peor:.1f} s; en total {time.time() - t0:.0f} s'); dice('sin errores', not E, str(E[:4])); x.close()

def sinred(b):
    'la copia de un solo archivo abre sin internet, y la lluvia lo dice'
    x, g, E = abre(b, UNO.as_uri(), 'cae', offline=True); dice('abre como archivo', g.listo); g.evaluate("elige('0801')"); dice('cambia de cantón', espera(g, "DAT.c==='0801'"))
    dice('dice que la lluvia necesita internet', espera(g, "/necesita internet/.test($('#ll-can').innerText)")); dice('no ofrece bajarse otra vez', g.locator('#desc a').count() == 0); e = [q for q in E if 'open-meteo' not in q and 'ERR_' not in q]; dice('sin errores del programa', not e, str(e[:3])); g.screenshot(path='tomas/visor_sinred.png'); x.close()

def guardado(b):
    'despues de abrirlo una vez, abre sin internet'
    x, g, E = abre(b, service_workers='allow'); espera(g, "!!navigator.serviceWorker.controller", 20); g.reload(); espera(g, 'window.LISTO===1'); espera(g, "caches.open('visor-1').then(k=>k.keys()).then(k=>k.length>3)", 20)
    k = g.evaluate("caches.open('visor-1').then(k=>k.keys()).then(k=>k.map(r=>r.url.split('/').slice(3).join('/')))"); dice('guarda la página y el cantón visto', any('datos/' in q for q in k) and '' in k, f'{len(k)} archivos')
    dice('no guarda la lluvia ajena', not any('open-meteo' in q for q in k)); x.set_offline(True); g.reload(); dice('abre sin internet', espera(g, 'window.LISTO===1'))
    c = g.evaluate("DAT.c==='0801'?'1303':'0801'"); g.evaluate('c=>{elige(c)}', c); dice('un cantón no visto lo dice', espera(g, "/no está guardado/.test($('#carga').textContent)", 15)); dice('sigue el que ya estaba', espera(g, "$('#canton').value===DAT.c&&$('#carga').hidden", 10)); x.close()

def viejo(b):
    'telefonos sin DecompressionStream: abre los datos a mano y son los mismos'
    x, g, E = abre(b); h = g.evaluate("[DAT.Z.n,DAT.Z.h.reduce((a,v)=>a+v,0),DAT.P.length,DAT.pob]"); x.close(); x, g, E = abre(b, antes='delete window.DecompressionStream;delete Array.prototype.at;delete CanvasRenderingContext2D.prototype.roundRect'); dice('abre', g.listo); dice('los mismos datos', h == g.evaluate("[DAT.Z.n,DAT.Z.h.reduce((a,v)=>a+v,0),DAT.P.length,DAT.pob]")); dice('sin errores', not E, str(E[:3])); x.close()

def responde(q):
    return lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=q)
def cae(b):
    'si la lluvia no llega, lo demas sigue'
    x, g, E = abre(b, red='cae'); dice('abre', g.listo); dice('avisa y ofrece probar otra vez', espera(g, "!!$('#ll-otra')")); x.unroute('https://api.open-meteo.com/**'); x.route('https://api.open-meteo.com/**', lluvia); g.click('#ll-otra'); dice('al probar otra vez, llega', espera(g, "!!LLU.r&&/48 horas/.test($('#ll-t').textContent)"))
    r = g.evaluate("(()=>{const c=CAN.find(c=>c.pr==='Manabí'),e=CAN.find(c=>c.pr==='Esmeraldas');return[cuenta(c).h48,cuenta(e).h48]})()"); dice('suma bien: 48 mm, y 41 con el ajuste de Manabí', abs(r[0] - 41.04) < .01 and abs(r[1] - 48) < .01, str(r)); x.close()
    # respuestas con forma rara
    for cuerpo, que in (('{"error":true}', 'respuesta con otra forma'), ('<html>', 'respuesta que no es de datos')):
        x, g, E = abre(b, red=responde(cuerpo)); dice(que + ': no inventa', espera(g, "!!LLU.e&&!LLU.r")); x.close()

# toca todo lo que se ve: botones, listas, casillas y mapas
TOCA = r"""()=>{let n=0;for(const e of document.querySelectorAll('button,select,input,canvas')){if(!e.getBoundingClientRect().width||e.id==='canton')continue;const da=t=>e.dispatchEvent(new Event(t,{bubbles:true}));if(e.tagName==='SELECT'){const o=[...e.options].filter(o=>!o.disabled);if(o.length)e.value=o[n%o.length].value;da('input');da('change')}else if(e.tagName==='INPUT'&&/range|text|search|number/.test(e.type)){e.value=e.type==='range'?e.max:e.type==='number'?'5':'San';da('input');da('change')}else if(e.tagName==='CANVAS'){const r=e.getBoundingClientRect();for(const t of['pointerdown','pointermove','pointerup'])e.dispatchEvent(new PointerEvent(t,{bubbles:true,pointerId:1,clientX:r.x+r.width/2,clientY:r.y+r.height/2}));e.dispatchEvent(new KeyboardEvent('keydown',{key:'+',bubbles:true}))}else if(e.type!=='file')e.click();n++}return n}"""
def lento(b):
    'internet lento: girar el telefono o tocar todo antes de que lleguen los datos no da fallas'
    x = b.new_context(viewport=dict(width=390, height=800), is_mobile=True, has_touch=True, service_workers='block'); x.route('https://api.open-meteo.com/**', lluvia); T = []
    def tarda(r):
        T.append(r.request.url); time.sleep(1.2); r.continue_()
    x.route('**/datos/*.gz*', tarda); g = x.new_page(); E = []; g.on('pageerror', lambda e: E.append('ERROR ' + str(e)[:200])); g.on('console', lambda m: E.append(m.text[:200]) if m.type == 'error' else None)
    g.goto(U + '#c=0801', wait_until='commit'); t = time.time(); n = 0
    while time.time() - t < 12:
        g.evaluate("()=>{if(document.body){dispatchEvent(new Event('resize'));scrollBy(0,40)}}"); n += g.evaluate(TOCA) if g.evaluate("typeof DAT!=='undefined'&&!DAT") else 0; g.wait_for_timeout(120)
        if g.evaluate('window.LISTO===1'): break
    g.set_viewport_size(dict(width=800, height=390)); g.wait_for_timeout(500); dice('abre después de ' + str(n) + ' toques', n > 30 and len(T) >= 2 and espera(g, 'window.LISTO===1') and g.evaluate("DAT.c==='0801'")); dice('no dice que algo falló', g.evaluate("$('#fallo').hidden")); dice('sin errores', not E, str(E[:3]))
    # se cambia de canton cuando el primero todavia no llega: gana el ultimo que se eligio
    g.goto('about:blank'); g.goto(U + '#c=0801', wait_until='commit'); espera(g, "document.querySelectorAll('#canton option').length===29"); antes = g.evaluate('!DAT'); g.select_option('#canton', '1303'); ok = espera(g, "!!DAT&&DAT.c==='1303'&&!!LLU.r"); g.wait_for_timeout(1500)
    dice('cambiar de cantón antes de tiempo', antes and ok and g.evaluate("DAT.c==='1303'&&$('#canton').value==='1303'&&$('#tit').textContent.includes('Chone')"), g.inner_text('#tit')); dice('sin errores al cambiar', not E and g.evaluate("$('#fallo').hidden"), str(E[:3])); x.close()
def descargas(b):
    'las cinco tablas se bajan y traen lo que dicen'
    x, g, E = abre(b, accept_downloads=True); espera(g, '!!LLU.r'); g.evaluate("elige('1303')"); espera(g, "DAT.c==='1303'"); N = g.evaluate("({parr:DAT.PA.length,agua:DAT.D.length,manz:DAT.id.length,rep:DAT.rp.reduce((a,r)=>a+Math.max(1,r.x.length),0),llu:29})")
    for k, n in N.items():
        with g.expect_download() as d: g.click(f'[data-b={k}]')
        f = f'tomas/{d.value.suggested_filename}'; d.value.save_as(f); s = open(f, encoding='utf-8-sig', newline='').read().split('\r\n'); c = [len(re.sub(r'"[^"]*"', '', l).split(';')) for l in s]; dice(f'{d.value.suggested_filename}', len(s) == n + 1 and len(set(c)) == 1 and not RARO.search('\n'.join(s)), f'{len(s) - 1} filas, {c[0]} columnas')
    dice('sin errores', not E, str(E[:3])); x.close()

def teclado(b):
    'se puede usar sin raton'
    x, g, E = abre(b); g.keyboard.press('Tab'); dice('lo primero es saltar al mapa', g.evaluate("document.activeElement.className") == 'salta'); g.focus('#m-agua'); k = g.evaluate('MA.v.k'); g.keyboard.press('+'); dice('acerca con +', g.evaluate('MA.v.k') > k); cx = g.evaluate('MA.v.cx'); g.keyboard.press('ArrowRight'); dice('mueve con las flechas', g.evaluate('MA.v.cx') > cx)
    g.fill('#g-bus', 'san'); g.press('#g-bus', 'Enter'); dice('busca un lugar por parte del nombre', g.evaluate('!!P.mk'), str(g.evaluate('P.mk&&P.mk[0]'))); g.fill('#g-bus', 'zzzz'); g.press('#g-bus', 'Enter'); dice('si no existe, lo dice', g.evaluate("!$('#tt').hidden&&/No aparece/.test($('#tt').textContent)"))
    # todo lo que se puede tocar tiene nombre
    s = g.evaluate("""()=>[...document.querySelectorAll('button,a,select,input,canvas')].filter(e=>!(e.innerText||'').trim()&&!e.getAttribute('aria-label')&&!(e.labels&&e.labels.length)&&!e.closest('[hidden],[aria-hidden]')).map(e=>e.outerHTML.slice(0,90))"""); dice('todo control tiene nombre', not s, str(s[:4])); x.close()

def telefono(b):
    'telefono: nada se sale por los lados y los botones se pueden tocar'
    x, g, E = abre(b, viewport=dict(width=360, height=740), device_scale_factor=2, is_mobile=True, has_touch=True)
    for c in ('0801', '1315', '1322'):
        g.evaluate('c=>{elige(c)}', c); espera(g, f"DAT.c==='{c}'"); g.wait_for_timeout(300); a = g.evaluate("[document.documentElement.scrollWidth,innerWidth]"); dice(f'{c}: cabe a lo ancho', a[0] <= a[1], str(a))
    s = g.evaluate("""()=>[...document.querySelectorAll('button,select,input,a.btn')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.height<31.5||r.width<31.5)}).map(e=>[e.id||e.textContent.slice(0,20),Math.round(e.getBoundingClientRect().height)])"""); dice('ningún botón mide menos de 32 puntos', not s, str(s[:5])); l = g.evaluate("[...document.querySelectorAll('input,select')].filter(e=>parseFloat(getComputedStyle(e).fontSize)<16).map(e=>e.id)"); dice('los campos no hacen zoom al tocarlos', not l, str(l)); dice('sin errores', not E, str(E[:3])); x.close()

def sello(b):
    'autoria una sola vez, sin datos privados, y el navegador no ejecuta programas ajenos'
    for f in (W / 'index.html', UNO):
        s = open(f, encoding='utf8').read(); s = s.split('<script type="application/json"')[0] + s.split('</script>', 1)[-1] if f == UNO else s; dice(f'{f.name}: una sola declaración de autoría', len(re.findall('elaborado por', s, re.I)) == 1 and len(re.findall('inteligencia artificial', s, re.I)) == 1); dice(f'{f.name}: sin correos ni carpetas personales', not re.search(r'[\w.]+@[\w.]+\.\w+|\b[A-Z]:[\\/]{1,2}[A-Za-z]', s))
    s = open(W / 'index.html', encoding='utf8').read(); i = s.index("'use strict'"); (W / 'cambiado.html').write_text(s[:i] + 'window.MALO=1;' + s[i:], encoding='utf8')
    try:
        x = b.new_context(service_workers='block'); g = x.new_page(); g.goto(U + 'cambiado.html'); g.wait_for_timeout(1500); dice('un programa cambiado no corre', g.evaluate('window.MALO===undefined&&window.LISTO===undefined')); dice('y la página lo dice', g.evaluate("!document.getElementById('viejo').hidden")); x.close()
    finally: os.remove(W / 'cambiado.html')
    x, g, E = abre(b, antes="try{Object.defineProperty(window,'localStorage',{get(){throw Error('no')}})}catch(e){}"); dice('abre aunque el navegador no deje guardar', g.listo and not [e for e in E if 'ERROR' in e], str(E[:3])); x.close()
    x, g, E = abre(b, U + '#c=%3Cscript%3E'); dice('una dirección rara abre el cantón de siempre', g.listo and g.evaluate("CAN.some(c=>c.c===DAT.c)")); x.close()

T = dict(cantones=cantones, sinred=sinred, guardado=guardado, viejo=viejo, cae=cae, lento=lento, descargas=descargas, teclado=teclado, telefono=telefono, sello=sello)
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    for n in sys.argv[1:] or T:
        print(f'--- {n}: {T[n].__doc__}', flush=True)
        try: T[n](b)
        except Exception as e: dice(n, False, repr(e)[:400])
    b.close()
print('Pruebas con falla:', len(MAL), MAL or ''); sys.exit(len(MAL) > 0)
