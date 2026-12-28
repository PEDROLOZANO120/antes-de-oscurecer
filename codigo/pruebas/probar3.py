# Horas distintas del dia, fin de anio y sin internet
import sys,datetime as dt
from playwright.sync_api import sync_playwright
from comun import pagina
U=pagina(); que=sys.argv[1]
V="()=>({reloj:document.querySelector('#reloj').innerText.replace(/\\s+/g,' '),h1:document.querySelector('#banda h1').textContent,p72:RES.r.p72&&Math.round(RES.r.p72),noche:RES.r.noche&&Math.round(RES.r.noche*10)/10,prov:[...document.querySelectorAll('#banda .prov')].map(e=>e.textContent.slice(0,60)),aviso:document.querySelector('#repite').innerText.slice(0,70),avisoINAMHI:document.querySelector('#f-aviso').checked})"
L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True)
    def nueva(h=None):
        c=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/New_York' if h and h[1]=='ny' else 'America/Guayaquil'); g=c.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)+str(e.stack)[:200]))
        if h: g.clock.install(time=dt.datetime.fromisoformat(h[0]+'-05:00'))
        return c,g
    if que=='horas':
        for h in [('2026-12-28T16:05:00',''),('2026-12-28T17:40:00','ny'),('2026-12-28T21:00:00',''),('2026-12-29T05:10:00',''),('2026-12-31T23:50:00',''),('2027-01-02T09:00:00','')]:
            c,g=nueva(h); g.goto(U)
            try: g.wait_for_function(L,timeout=30000); print(h[0],g.evaluate(V))
            except Exception as e: print(h[0],'NO LISTO',str(e)[:80])
            print('   errores',g.er or 'ninguno'); c.close()
    else:
        c,g=nueva(); c.set_offline(True); g.goto(U); g.wait_for_function(L,timeout=40000); print('sin internet, primera vez',g.evaluate(V)); g.click('#man-d summary') if g.locator('#man-d[open]').count()==0 else None; g.fill('#f-p72','40'); g.fill('#f-noche','20'); print('  a mano 40/20 ->',g.evaluate(V)['h1']); g.click('.tabs [data-t=gente]'); print('  sectores',g.evaluate("()=>sectores().length"),'errores',g.er or 'ninguno'); c.close()
        c,g=nueva(); g.goto(U); g.wait_for_function(L,timeout=40000); a=g.evaluate(V); c.new_cdp_session(g).send('Network.clearBrowserCache'); c.set_offline(True); g.reload(); g.wait_for_function(L,timeout=40000); d=g.evaluate(V); print(g.inner_text('#medidores').replace(chr(10),' ')[:420]); print('con internet',a['h1'],a['p72'],a['noche'],'| luego sin internet',d['h1'],d['p72'],d['noche'],'errores',g.er or 'ninguno'); c.close()
    b.close()
