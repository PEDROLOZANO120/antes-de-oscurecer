import sys,time,re
from playwright.sync_api import sync_playwright
from comun import pagina
U=pagina(); que=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True); mv=que=='movil'
    c=b.new_context(viewport={'width':390,'height':844} if mv else {'width':1360,'height':900},color_scheme='dark' if que=='oscuro' else 'light',is_mobile=mv,has_touch=mv,locale='es-EC',timezone_id='America/Guayaquil',accept_downloads=True); g=c.new_page(); g.set_default_timeout(9000); er=[]; g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'version.json' not in str(m.location) else None); g.on('pageerror',lambda e:er.append('EXC '+str(e)+str(e.stack)[:300])); g.on('dialog',lambda d:d.accept())
    g.goto(U); L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"; g.wait_for_function(L,timeout=45000)
    if que=='marcar':
        g.click('.tabs [data-t=gente]'); g.click('#faltan [data-fa="El Embudo"]'); g.wait_for_timeout(200); bx=g.locator('#mapa').bounding_box()
        g.mouse.click(bx['x']+30,bx['y']+300); print('toque en vacio ->',g.inner_text('#marcando').split('\n')[-1])
        q=g.evaluate("()=>{const i=DAT.id.findIndex((x,j)=>DAT.nv[j]===3&&DAT.P[j]&&DAT.p[j]>200);encuadra([i],700);const[a,b]=PX(DAT.px[i],DAT.py[i]);return[a,b,DAT.id[i],DAT.p[i]]}"); g.wait_for_timeout(150); bx=g.locator('#mapa').bounding_box()
        g.mouse.click(bx['x']+q[0],bx['y']+q[1]); print('una por una',q[2:],'->',g.evaluate("()=>M.ed.i.map(i=>DAT.id[i])")); g.click('#marcando [data-r="150"]'); q=g.evaluate("()=>{const i=DAT.id.findIndex((x,j)=>DAT.nv[j]===2&&DAT.P[j]&&DAT.p[j]>40);encuadra([i],900);const[a,b]=PX(DAT.px[i],DAT.py[i]);return[a,b]}"); g.wait_for_timeout(120); g.mouse.click(bx['x']+q[0],bx['y']+q[1]); g.wait_for_timeout(100); print('circulo:',g.inner_text('#marcando')[:60].replace('\n',' ')); g.screenshot(path='tomas/m1.png'); g.click('#marcando [data-fin="1"]'); print('sectores',g.evaluate("()=>sectores().map(s=>s.n+':'+s.i.length+(s.of?' orden':''))")[-2:])
        g.fill('[data-al="0"]','200'); g.press('[data-al="0"]','Tab'); g.wait_for_timeout(100); print('cupos:',g.inner_text('#cupos').split('\n')[-1][:140]); g.click('[data-s="5"]'); g.wait_for_timeout(300); g.screenshot(path='tomas/m2.png')
        with g.expect_download() as d: g.click('#b-guarda')
        d.value.save_as('tomas/copia.json'); g.click('[data-s="9"]'); g.click('[data-del="9"]'); n1=g.evaluate("()=>sectores().length"); g.set_input_files('#f-abre','tomas/copia.json'); g.wait_for_function("n=>sectores().length>n",arg=n1); g.wait_for_timeout(100); t0=g.inner_text('#copia-n'); print('borrado',n1,'-> copia abierta',g.evaluate("()=>[sectores().length,sectores()[9].i.length,E.alb['0801'][0].l]"),g.inner_text('#copia-n'))
        open('tomas/mala.json','w').write('{"app":"otra"}'); g.set_input_files('#f-abre','tomas/mala.json'); g.wait_for_function("t=>document.querySelector('#copia-n').innerText!==t",arg=t0); print('copia mala:',g.inner_text('#copia-n')); g.reload(); g.wait_for_function(L,timeout=45000); print('tras recargar',g.evaluate("()=>sectores().length"))
    if que=='noche':
        g.click('.tabs [data-t=noche]'); T=g.evaluate("()=>[90,60,30,0].map(m=>hhmm(Date.now()-m*6e4))");
        for t,n in zip(T,(0,8,22,41)): g.fill('#g-h',t); g.fill('#g-mm',str(n)); g.click('#g-ok'); print(t,n,'mm ->',g.inner_text('#g-res').replace('\n',' | ')[:150])
        g.screenshot(path='tomas/n1.png'); g.reload(); g.wait_for_function(L,timeout=45000); print('tras recargar lecturas:',g.evaluate("()=>JSON.stringify(E.bot).slice(0,160)"))
        g.click('.tabs [data-t=decidir]'); H="()=>[document.querySelector('#banda h1').textContent,Math.round(RES.r.p72),Math.round(RES.r.noche*10)/10]"; print('inicio',g.evaluate(H)); g.check('#f-orden'); print('pedido oficial',g.evaluate(H)); g.uncheck('#f-orden'); g.click('#man-d summary')
        for a,n in ((25,18),(25,5),(15,18),(110,2),(70,2),(10,2)): g.fill('#f-p72',str(a)); g.fill('#f-noche',str(n)); print('mis datos',a,n,g.evaluate(H))
        g.uncheck('#f-aviso'); print('sin advertencia 10/2',g.evaluate(H)); g.click('#f-borra'); print('borrado',g.evaluate(H)); g.screenshot(path='tomas/n2.png')
    if que in('papel','papel29'):
        if que=='papel29': g.click('#b-29'); g.wait_for_function("()=>document.querySelector('#tabla29 table')",timeout=60000)
        g.click('.tabs [data-t=papeles]')
        for d in (['cantones'] if que=='papel29' else ['plenaria','resolucion','mensajes','brigada','mirar','tramos','botella','m_prov','m_canton','m_pob']):
            g.click(f'#doc-n [data-d={d}]'); g.wait_for_selector('#hoja .lamina svg') if d[:2]=='m_' else g.wait_for_timeout(60); f=g.pdf(path=f'tomas/{d}.pdf',prefer_css_page_size=True,print_background=True); n=len(re.findall(rb'/Type\s*/Page\b',f)); t=g.inner_text('#hoja'); print(d,n,'hojas'); er+=[f'{d}: {n} hojas'] if d in('plenaria','m_prov','m_canton','m_pob') and n!=1 else []; er+=[f'{d}: dato vacío'] if re.search(r'NaN|undefined|\[object',t) else []
    if que in('movil','oscuro'):
        for k in ['decidir','gente','noche','maquinas','papeles','prueba']: g.click(f'.tabs [data-t={k}]'); g.wait_for_timeout(350); g.screenshot(path=f'tomas/{que}_{k}.png',full_page=True); w=g.evaluate("()=>[document.documentElement.scrollWidth,innerWidth]"); print(k,w,'DESBORDA' if w[0]>w[1] else 'ok')
    print('errores',er[:5] or 'ninguno'); b.close()
