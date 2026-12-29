# Prueba de uso: marcar sectores, cupos, guardia nocturna, repetir noches, 29 cantones, copias, papeles en PDF
import sys,time,json,re
from playwright.sync_api import sync_playwright
from comun import pagina
U=pagina(); que=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True); c=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil',accept_downloads=True); g=c.new_page(); er=[]; g.on('console',lambda m:er.append(m.text) if m.type=='error' and 'version.json' not in str(m.location) else None); g.on('pageerror',lambda e:er.append('EXC '+str(e)+str(e.stack)[:300])); g.on('dialog',lambda d:d.accept())
    g.goto(U); L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"; g.wait_for_function(L,timeout=45000); est=lambda:g.evaluate("()=>({c:can(E.canton).n,est:RES.r.est,p72:Math.round(RES.r.p72),noche:Math.round(RES.r.noche*10)/10,zona:RES.r.nom,h1:document.querySelector('#banda h1').textContent,sin:RES.r.sin})")
    if que=='uso':
        print(est()); g.screenshot(path='tomas/uso0.png'); g.click('.tabs [data-t=gente]'); print('total',g.inner_text('#total')[:120].replace('\n',' | '))
        g.click('#faltan [data-fa="El Embudo"]'); g.wait_for_timeout(200); g.click('#marcando [data-r="150"]'); bx=g.locator('#mapa').bounding_box(); g.mouse.click(bx['x']+bx['width']*.52,bx['y']+bx['height']*.35); g.wait_for_timeout(200); print('marcando:',g.inner_text('#marcando')[:80].replace('\n',' ')); g.screenshot(path='tomas/uso1.png'); g.click('#marcando [data-fin="1"]'); g.wait_for_timeout(200); print('sectores',g.evaluate("()=>sectores().map(s=>s.n+':'+s.i.length+(s.of?' orden':''))"));
        g.fill('[data-al="0"]','200'); g.press('[data-al="0"]','Tab'); g.wait_for_timeout(100); print('cupos',g.inner_text('#cupos').split('\n')[-1][:120]); g.click('[data-s="5"]'); g.wait_for_timeout(300); g.screenshot(path='tomas/uso2.png'); print('detalle',g.inner_text('.det')[:400].replace('\n',' | '))
        with g.expect_download() as d: g.click('#b-guarda')
        d.value.save_as('tomas/copia.json'); g.click('[data-s="9"]'); g.click('[data-del="9"]'); n1=g.evaluate("()=>sectores().length"); g.set_input_files('#f-abre','tomas/copia.json'); g.wait_for_timeout(300); print('tras borrar',n1,'tras abrir copia',g.evaluate("()=>sectores().length"),g.inner_text('#copia-n'))
        g.click('.tabs [data-t=noche]'); T=g.evaluate("()=>[90,60,30,0].map(m=>hhmm(Date.now()-m*6e4))")
        for t,n in zip(T,(0,8,22,41)): g.fill('#g-h',t); g.fill('#g-mm',str(n)); g.click('#g-ok')
        print('guardia',g.inner_text('#g-res').replace('\n',' | ')); g.screenshot(path='tomas/uso3.png'); g.reload(); g.wait_for_function(L,timeout=45000); print('tras recargar',g.evaluate("()=>[sectores().length,Object.keys(E.bot['0801'])]"))
        g.click('.tabs [data-t=decidir]'); g.check('#f-orden'); print('con pedido oficial',est()['h1']); g.uncheck('#f-orden'); g.click('#man-d summary'); g.fill('#f-p72','25'); g.fill('#f-noche','18'); print('con mis datos 25/18',est()); g.click('#f-borra'); print('borrado',est()['h1'])
    if que=='repite':
        g.click('.tabs [data-t=prueba]'); R=g.evaluate("()=>[...document.querySelectorAll('[data-rep]')].map(b=>b.dataset.rep)")
        for r in R:
            t=time.time(); g.click('.tabs [data-t=prueba]'); g.click(f'[data-rep="{r}"]'); g.wait_for_function(L,timeout=45000); print(r,est(),round(time.time()-t,1),'s')
        g.screenshot(path='tomas/rep.png'); g.click('#b-hoy'); g.wait_for_function(L,timeout=45000); print('hoy',est())
    if que=='todos':
        g.click('#b-29'); g.wait_for_function("()=>document.querySelector('#tabla29 table')",timeout=60000); print(g.inner_text('#tabla29 p')); print('\n'.join(g.evaluate("()=>[...document.querySelectorAll('#tabla29 tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' '))"))); g.click('.tabs [data-t=papeles]')
        for d in ['plenaria','resolucion','mensajes','brigada','mirar','tramos','botella','cantones','m_prov','m_canton','m_pob']:
            g.click(f'#doc-n [data-d={d}]'); g.wait_for_selector('#hoja .lamina svg') if d[:2]=='m_' else g.wait_for_timeout(100); g.emulate_media(media='print'); f=g.pdf(path=f'tomas/{d}.pdf',prefer_css_page_size=True,print_background=True); g.emulate_media(media='screen'); n=len(re.findall(rb'/Type\s*/Page\b',f)); t=g.inner_text('#hoja'); print(d,n,'hojas'); er+=[f'{d}: {n} hojas'] if d in('plenaria','m_prov','m_canton','m_pob') and n!=1 else []; er+=[f'{d}: dato vacío'] if re.search(r'NaN|undefined|\[object',t) else []
    print('errores',er[:5] or 'ninguno'); b.close()
