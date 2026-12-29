# Aviso, autoria, filtro por provincia y descarga; abierto como archivo y como pagina web (servidor local)
import sys,threading,http.server,functools,os,pathlib,urllib.request
from playwright.sync_api import sync_playwright
from comun import pagina
que=sys.argv[1] if len(sys.argv)>1 else 'archivo'; F=pathlib.Path(urllib.request.url2pathname(pagina()[8:] if os.name=='nt' else pagina()[7:])) if pagina().startswith('file:') else None
if que=='web':
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a): pass
    h=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=str(F.parent))); threading.Thread(target=h.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{h.server_port}/{F.name}'
elif que.startswith('http'): U=que; que='web'
else: U=pagina()
L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True); c=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil',accept_downloads=True); g=c.new_page(); er=[]; g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'version.json' not in str(m.location) else None); g.on('pageerror',lambda e:er.append('EXC '+str(e))); g.on('requestfailed',lambda r:er.append('RED '+r.url[:90]))
    g.goto(U); g.wait_for_function(L,timeout=45000); print(U[:60],'|',g.inner_text('#banda h1'),g.evaluate("()=>[Math.round(RES.r.p72),Math.round(RES.r.noche*10)/10,RES.r.nom]"))
    for k in ['decidir','gente','noche','maquinas','papeles','prueba']: g.click(f'.tabs [data-t={k}]'); g.wait_for_timeout(120); assert g.is_visible('.oficial') and g.is_visible('.pie-g'),k
    g.click('.tabs [data-t=decidir]'); g.click('.pie-g button'); g.wait_for_timeout(500); r=g.evaluate("()=>{const r=document.querySelector('#autoria').getBoundingClientRect();return[TAB,Math.round(r.top),innerHeight]}"); print('enlace de autoria ->',r); assert r[0]=='prueba' and 0<r[1]<r[2]
    print(g.inner_text('#autoria')[:900]); print('secciones de autoria',g.locator('#autoria').count())
    print('descarga visible:',g.locator('#autoria a[download]').count())
    if que=='web':
        with g.expect_download() as d: g.click('#autoria a[download]')
        d.value.save_as('tomas/bajado.html'); print('bajado',d.value.suggested_filename,os.path.getsize('tomas/bajado.html'))
    g.screenshot(path=f'tomas/autoria.png'); g.click('.tabs [data-t=decidir]'); g.click('#b-29'); g.wait_for_function("()=>document.querySelector('#tabla29 table')",timeout=60000)
    n=lambda:g.evaluate("()=>document.querySelectorAll('#tabla29 tbody tr').length"); a=n(); g.select_option('#p-29','Esmeraldas'); e=n(); t=g.inner_text('#tabla29 p'); g.locator('#tabla29').scroll_into_view_if_needed(); g.screenshot(path='tomas/prov.png'); g.select_option('#p-29','Manabí'); m=n(); g.select_option('#p-29','Esmeraldas'); print('filas',a,e,m,'|',t); assert (a,e,m)==(29,7,22)
    g.click('.tabs [data-t=papeles]'); g.click('#doc-n [data-d=cantones]'); print(g.inner_text('#hoja h1'),g.evaluate("()=>document.querySelectorAll('#hoja tbody tr').length")); g.pdf(path='tomas/cantones_esm.pdf',prefer_css_page_size=True,print_background=True)
    g.click('#doc-n [data-d=brigada]'); print(g.inner_text('#hoja .pie:last-child')[-230:]); g.reload(); g.wait_for_function(L,timeout=45000); print('recuerda provincia',g.evaluate("()=>[E.prov,document.querySelector('#p-29').value]"))
    print('errores',er[:5] or 'ninguno'); b.close()
