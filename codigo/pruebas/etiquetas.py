# ¿Cada nombre del gráfico de noches queda junto a su propio punto, en cualquier ancho?
from playwright.sync_api import sync_playwright
from comun import pagina
U=pagina(); L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"
J="""()=>{const s=document.querySelector('#disp'),q=[...s.querySelectorAll('circle')].filter(c=>c.getAttribute('fill')==='var(--salir)').map(c=>[+c.getAttribute('cx'),+c.getAttribute('cy'),+c.getAttribute('r')]);const o=[];for(const t of s.querySelectorAll('text[paint-order]')){if(/^(Hoy|Esa)/.test(t.textContent))continue;const x=+t.getAttribute('x'),y=+t.getAttribute('y')-4,l=t.previousElementSibling&&t.previousElementSibling.tagName==='line'&&t.previousElementSibling.getAttribute('stroke')==='var(--tinta2)';const d=q.map(c=>Math.hypot(c[0]-x,c[1]-y)-c[2]);const m=d.indexOf(Math.min(...d));const pr=PP.filter(p=>p.p[5]);const dueno=pr.findIndex(p=>t.textContent.startsWith(PRU.s[p.p[0]]+', '+(+p.p[1].slice(3))+' '));const c=pr[dueno];const mio=Math.hypot(c.x-x,c.y-y)-c.r;o.push([t.textContent,l?'con línea':'',Math.round(mio),Math.round(d[m]),l||mio<=d[m]+.01])}return[s.clientWidth,q.length,o]}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge'); g=b.new_page(viewport={'width':1360,'height':900}); g.goto(U); g.wait_for_function(L,timeout=45000); g.click('.tabs [data-t=prueba]'); mal=0
    for w in(620,680,740,790,840,900,1000,1100,1200,1360,1600,1900):
        g.set_viewport_size({'width':w,'height':900}); g.click('.tabs [data-t=decidir]'); g.click('.tabs [data-t=prueba]'); g.wait_for_timeout(250); a,n,o=g.evaluate(J); m=[x for x in o if not x[4]]; mal+=len(m); print(w,'ancho del gráfico',a,'puntos',n,'nombres',len(o),'con línea',[x[0] for x in o if x[1]],'MAL' if m else 'bien',m)
        if w in(790,1360): g.locator('#disp').screenshot(path=f'tomas/etq_{w}.png')
    print('total mal',mal); b.close()
