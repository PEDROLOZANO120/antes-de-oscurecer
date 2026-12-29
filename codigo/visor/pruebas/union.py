# El visor y el tablero juntos, en la direccion que van a tener publicados (servidos desde esta copia, sin internet para esa direccion)
import sys, os, re, time, json, mimetypes, gzip, struct, glob
from playwright.sync_api import sync_playwright
CASA = 'https://pedrolozano120.github.io/antes-de-oscurecer/'
R = __import__('pathlib').Path(__file__).resolve().parents[3]; os.makedirs('tomas', exist_ok=True)
mal = []
def dice(t, bien, d=''):
    print('bien ' if bien else 'FALLA', t, d, flush=True)
    if not bien: mal.append(t)
def sirve(r, u=None):
    if not isinstance(u, str): u = r.request.url.split('#')[0].split('?')[0][len(CASA):]
    f = str(R / (u if u and not u.endswith('/') else u + 'index.html'))
    if not f or not os.path.isfile(f): return r.fulfill(status=404, body='no')
    r.fulfill(status=200, body=open(f, 'rb').read(), content_type='text/html; charset=utf-8' if f.endswith('.html') else 'application/gzip' if f.endswith('.gz') else mimetypes.guess_type(f)[0] or 'application/octet-stream')
def espera(g, x, seg=30):
    t = time.time()
    while time.time() - t < seg:
        try:
            if g.evaluate(x): return True
        except Exception: pass
        time.sleep(.08)
    return False
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    x = b.new_context(viewport=dict(width=1366, height=860), service_workers='block')
    x.route(CASA + '**', sirve); x.route(re.compile(r'open-meteo|gibs'), lambda r: r.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body='[]'))   # sin consultar los servicios de lluvia
    E = []
    def oye(g):
        g.on('pageerror', lambda e: E.append('ERROR ' + str(e)[:300])); g.on('console', lambda m: E.append(m.text[:200]) if m.type == 'error' and 'favicon' not in m.text else None)
        g.on('dialog', lambda d: (E.append('DIALOGO ' + d.message[:80]), d.dismiss()))
    x.on('page', oye)
    g = x.new_page(); g.goto(CASA + 'visor/#c=1303'); dice('abre el visor', espera(g, 'window.LISTO===1'))
    n = g.evaluate("""()=>{irA('gente');const D=DAT,q=D.bus.get('San Antonio')||[D.px[0],D.py[0]];const I=[...D.p.keys()].filter(i=>D.p[i]>0).sort((a,b)=>Math.hypot(D.px[a]-q[0],D.py[a]-q[1])-Math.hypot(D.px[b]-q[0],D.py[b]-q[1])).slice(0,6);P.multi=1;for(const i of I)P.S.add(i);pintaFicha();MG.dibuja();return I.map(i=>D.id[i])}""")
    g.fill('#g-nom', 'Orillas de San Antonio'); g.wait_for_timeout(200)
    dice('propone el peligro segun la altura', g.evaluate("$('#g-pel').value===(porRio(DAT,[...P.S])?'rio':'lad')"), g.evaluate("$('#g-pel').value")); g.select_option('#g-pel', 'rio')
    g.evaluate("()=>{const i=[...P.S][5];P.S.delete(i);pintaFicha();P.S.add(i);pintaFicha()}"); dice('lo escrito no se pierde al tocar otra manzana', g.evaluate("$('#g-nom').value+$('#g-pel').value") == 'Orillas de San Antoniorio'); g.screenshot(path='tomas/union0.png')
    with x.expect_page() as nueva: g.click('#g-lleva')
    t = nueva.value; dice('el boton abre el tablero', t.url.startswith(CASA) and '/visor' not in t.url)
    dice('llega marcado en el mapa', espera(t, "window.ADO===1&&!!M.ed&&!!DAT&&DAT.c==='1303'"), str(t.evaluate('M.ed&&[M.ed.n,M.ed.i.length,TAB,location.hash]')))
    dice('son las mismas manzanas', t.evaluate('M.ed.i.map(i=>DAT.id[i]).sort().join()') == ','.join(sorted(n)))
    t.wait_for_timeout(1500); t.screenshot(path='tomas/union1.png')
    antes = t.evaluate("JSON.stringify((E.sect['1303']||[]).map(s=>s.n))"); dice('todavia no se guarda', 'Orillas' not in antes, antes)
    dice('la direccion queda limpia', t.evaluate('location.hash') == '')
    t.click('#marcando [data-fin="1"]'); t.wait_for_timeout(400); t.screenshot(path='tomas/union2.png')
    dice('con Listo queda guardado', t.evaluate("JSON.parse(localStorage.getItem('antes_de_oscurecer_v1')).sect['1303'].some(s=>s.n==='Orillas de San Antonio'&&s.ids.length===6)"))
    dice('queda como sector del rio', t.evaluate("E.sect['1303'].at(-1).t") == 'río' and 'por el río' in t.inner_text('#sectores') and 'nivel del agua' in t.inner_text('#sectores')); dice('la hoja de la plenaria lo nombra', t.evaluate("PAP.plenaria().includes('Por el río, según el nivel del agua')||selS().some(o=>o.s.t==='río')"))
    t.reload(); espera(t, "window.ADO===1&&!!DAT"); dice('al recargar sigue ahi y no se repite', t.evaluate("E.canton==='1303'&&E.sect['1303'].filter(s=>/^Orillas/.test(s.n)).length") == 1)
    # el mismo sector otra vez, y se cancela
    cod = '.'.join(i[4:] for i in n); t.evaluate("h=>location.hash=h", f'c=1303&n=Orillas%20de%20San%20Antonio&s={cod}'); espera(t, '!!M.ed'); dice('repetido: cambia el nombre', t.evaluate('M.ed.n') == 'Orillas de San Antonio 2')
    t.click('#marcando [data-fin="0"]'); dice('con Cancelar no se guarda', t.evaluate("E.sect['1303'].filter(s=>/^Orillas/.test(s.n)).length") == 1)
    # enlaces malos
    for h, que, v in (('c=9999&n=x&s=' + cod, 'canton que no existe', "!M.ed&&E.canton==='1303'"), ('c=1303&n=hola&s=abc.12.%3Cscript%3E', 'codigos malos', '!M.ed'), ('c=0801&n=&s=' + cod, 'sin nombre: solo abre el canton', "!M.ed&&E.canton==='0801'"),
                      ('c=1303&n=' + '%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E%E2%80%AEabc' + '&s=' + cod, 'nombre con programa adentro', "!!M.ed&&!document.querySelector('#marcando img')&&!/\\u202e/.test(M.ed.n)"), ('c=1301&n=Fuera&s=99999999999.99999999998', 'manzanas que no existen', "!M.ed&&/no están en este mapa/.test($('#sect-n').textContent)")):
        t.evaluate("h=>location.hash=h", h); t.wait_for_timeout(2500); dice(que, t.evaluate(v), str(t.evaluate('[E.canton,M.ed&&M.ed.n]'))); t.evaluate("()=>{const b=$('#marcando [data-fin=\"0\"]');if(b&&!$('#marcando').hidden)b.click()}")
    # los enlaces del tablero al visor siguen al canton
    dice('los enlaces al visor llevan el canton', t.evaluate("[...document.querySelectorAll('.a-visor')].map(a=>a.href).join()") == ','.join([CASA + 'visor/#c=1301'] * 3))
    # todas las manzanas de los 29 cantones existen en los dos
    f = 0; tot = 0
    for a in sorted(glob.glob(str(R / 'visor/datos/[01]*.gz'))):
        q = gzip.open(a).read(); k = struct.unpack('<I', q[:4])[0]; D = json.loads(q[4:4 + k]); I = D['b']['id']; t.evaluate("c=>elige(c)&&0", D['c']); espera(t, f"!!DAT&&DAT.c==='{D['c']}'")
        s = t.evaluate("I=>I.filter(i=>DAT.ix.get(i)==null).length", I); f += s; tot += len(I)
        if s: print('  faltan', D['c'], s, 'de', len(I))
    dice('las manzanas del visor estan en el tablero', f == 0, f'{tot} en 29 cantones')
    # una institucion que publica su propia copia: sus enlaces se quedan en su sitio; si no puso el visor, llevan al publico
    for con in (True, False):
        otra = 'https://coe.ejemplo.test/tablero/'; y = b.new_context(service_workers='block'); y.route(CASA + '**', sirve); y.route(re.compile(r'open-meteo|gibs'), lambda r: r.abort())
        def suya(r):
            u = r.request.url.split('#')[0].split('?')[0][len(otra):]
            if u.startswith('visor/') and not con: return r.fulfill(status=404, body='no')
            sirve(r, u)
        y.route(otra + '**', suya); q = y.new_page(); q.goto(otra + '#c=1301'); espera(q, "window.ADO===1&&!!DAT&&DAT.c==='1301'"); q.wait_for_timeout(500); h = q.evaluate("$$('.a-visor').map(a=>a.href)")
        dice('copia propia con visor: enlaza al suyo' if con else 'copia propia sin visor: enlaza al publico', len(h) >= 3 and all(z == (otra if con else CASA) + 'visor/#c=1301' for z in h), str(h[:1]))
        if con: q.goto(otra + 'visor/#c=1301'); espera(q, 'window.LISTO===1'); dice('y su visor vuelve a su tablero', q.evaluate("$('#al-tablero').href") == otra + '#c=1301', q.evaluate("$('#al-tablero').href"))
        y.close()
    dice('sin errores', not E, str(E[:5])); b.close()
print('con falla:', len(mal))
