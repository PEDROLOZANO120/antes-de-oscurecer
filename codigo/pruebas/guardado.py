# ¿Se conservan las lecturas de la guardia? recarga | falla | dos
import sys
from playwright.sync_api import sync_playwright
from comun import pagina
que=sys.argv[1]; U=pagina()
L="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"; N="()=>Object.values(E.bot['0801']||{}).flat().length"
def anota(g,v): g.click('.tabs [data-t=noche]'); g.fill('#g-mm',str(v)); g.click('#g-ok')
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge'); c=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil'); er=[]
    def abre():
        g=c.new_page(); g.on('pageerror',lambda e:er.append(str(e))); g.goto(U); g.wait_for_function(L,timeout=45000); return g
    g=abre()
    if que=='recarga':
        for n,esp in enumerate((0,40,500),1):
            anota(g,5+n)
            if esp: g.wait_for_timeout(esp)
            g.reload(); g.wait_for_function(L,timeout=45000); print(f'recarga a los {esp} ms: {g.evaluate(N)} de {n}')
        anota(g,30); g.close(); g=abre(); print('cerrar enseguida:',g.evaluate(N),'de 4 | aviso oculto:',g.evaluate("()=>document.querySelector('#nosave').hidden"))
        print('peso guardado (KB):',g.evaluate("()=>Object.fromEntries(Object.keys(localStorage).map(k=>[k,Math.round(localStorage[k].length/1024)]))"))
    if que=='falla':
        g.evaluate("()=>{const o=Storage.prototype.setItem;window.__o=o;Storage.prototype.setItem=function(k,v){if(k===CL&&localStorage.getItem('ado_sat'))throw new DOMException('lleno','QuotaExceededError');return o.call(this,k,v)}}"); anota(g,12)
        print('sin espacio: aviso oculto',g.evaluate("()=>document.querySelector('#nosave').hidden"),'| guardada',g.evaluate("()=>JSON.stringify(JSON.parse(localStorage.getItem(CL)).bot).length>10"))
        g.evaluate("()=>{Storage.prototype.setItem=()=>{throw new DOMException('no','SecurityError')}}"); anota(g,15); print('sin permiso: aviso visible',g.is_visible('#nosave'),'|',g.inner_text('#nosave')); g.screenshot(path='tomas/nosave.png')
    if que=='dos':
        h=abre(); anota(g,9); h.wait_for_timeout(300); print('la otra pestaña ya la tiene:',h.evaluate(N)); anota(h,14); g.wait_for_timeout(300); print('primera',g.evaluate(N),'segunda',h.evaluate(N),'en disco',g.evaluate("()=>Object.values(JSON.parse(localStorage.getItem(CL)).bot['0801']).flat().length"),'| texto en la primera:',g.inner_text('#g-res')[:60].replace('\n',' '))
        h.click('.tabs [data-t=gente]'); n0=g.evaluate("()=>sectores().length"); h.click('[data-s="8"]'); h.once('dialog',lambda d:d.accept()); h.click('[data-del="8"]'); g.wait_for_timeout(300); print('sectores: antes',n0,'primera',g.evaluate("()=>sectores().length"),'segunda',h.evaluate("()=>sectores().length"))
    print('errores',er or 'ninguno'); b.close()
