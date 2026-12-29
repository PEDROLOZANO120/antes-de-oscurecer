# Que hace el tablero cuando algo sale mal. La lluvia y el pronostico son inventados; no usa internet
# Uso: python fallas.py noche | satelite | pronostico | firme | botella | hoja | equipo
import sys,re,datetime as dt
from playwright.sync_api import sync_playwright
from falso import Falso
from comun import pagina
U=pagina(); que=sys.argv[1] if len(sys.argv)>1 else 'noche'; mal=[]
LISTO="()=>typeof RES!=='undefined'&&RES&&!cargando&&DAT&&DAT.c===E.canton"
VE="()=>({t:document.querySelector('#banda h1').textContent,b:document.querySelector('#banda').innerText.replace(/\\s+/g,' '),m:document.querySelector('#medidores').innerText.replace(/\\s+/g,' '),e:RES.r.est,p:RES.r.p72==null?null:Math.round(RES.r.p72*10)/10,n:RES.r.noche==null?null:Math.round(RES.r.noche*10)/10,sin:RES.r.sin,mod:RES.r.mod||0,orden:document.querySelector('#f-orden').checked})"
def ve(que,bien,x=''):
    print('  bien ' if bien else '  FALLA',que,x if not bien or isinstance(x,str) else ''); bien or mal.append(que)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    def abre(h,canton=None,**k):
        c=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil'); g=c.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)[:200])); f=Falso(h,**k); f.instala(g); g.clock.install(time=f.n); g.f=f; g.goto(U); g.wait_for_function(LISTO,timeout=40000)
        if canton: g.evaluate("c=>elige(c)",canton); g.wait_for_function(LISTO,timeout=40000)
        return g
    def hora(g,h,**k):      # la misma persona vuelve a abrir la pagina a otra hora
        for a,v in k.items(): setattr(g.f,a,v)
        g.f.n=dt.datetime.fromisoformat(h).replace(tzinfo=Falso('2026-01-01').n.tzinfo); g.clock.set_system_time(g.f.n); g.reload(); g.wait_for_function(LISTO,timeout=40000); return g.evaluate(VE)
    def fin(g): ve('el programa no se detuvo',not g.er,g.er[:2] or ''); g.context.close()
    if que=='noche':
        g=abre('2026-12-28T17:00:00','0802',mm=.1,ec=.3); g.check('#f-orden'); r=g.evaluate(VE); ve('17:00, con pedido oficial: salir',r['e']=='salir' and r['orden'],r)
        r=hora(g,'2026-12-29T00:10:00'); ve('00:10, la misma noche: sigue salir y sigue el pedido',r['e']=='salir' and r['orden'],r); ve('00:10, dice que vale lo decidido ayer','decidió ayer por la tarde, hasta las 08:00' in g.inner_text('#repite'),g.inner_text('#repite'))
        ve('00:10, el reloj dice cuando amanece','Amanece a las 06:' in g.inner_text('#reloj'),g.inner_text('#reloj')); ve('00:10, pasos de noche','Cuente quién se quedó' in g.inner_text('#pasos'),g.inner_text('#pasos')[:200])
        g.click('.tabs [data-t=papeles]'); h=g.inner_text('#hoja'); ve('00:10, el papel dice de que noche es','Noche del 28 al 29' in h,h[:300])
        r=hora(g,'2026-12-29T07:50:00'); ve('07:50, todavia salir',r['e']=='salir' and r['orden'],r); r=hora(g,'2026-12-29T08:05:00'); ve('08:05, empieza otro dia sin la marca de ayer',r['e']!='salir' and not r['orden'],r); fin(g)
        for cn,fr in(('0801','no obliga a sacar a más gente todavía'),('0802','no obliga a salir todavía')):
            g=abre('2026-12-28T22:00:00',cn,mm=.05,ec=.1); r=g.evaluate(VE); ve(f'22:00 en {cn}, preparar: el texto no niega una orden vigente',r['e']=='preparar' and fr in r['b'] and 'No se dio la orden' not in r['b'],r['b'][:200]); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.05,ec=.1); D="()=>{const x=document.createElement('div');x.innerHTML=PAP.plenaria();return x.innerText+document.querySelector('#pasos').innerText}"; t=g.evaluate(D); ve('16:05: pide volver a mirar a las 17:00','revisa a las 17:00' in t and 'mirar a las 17:00' in t)
        hora(g,'2026-12-28T17:40:00'); t=g.evaluate(D); ve('17:40: ya no pide mirar a las 17:00','17:00' not in t and 'revisa antes de las 18:00' in t and 'mirar antes de las 18:00' in t); fin(g)
        TX="()=>{const x=document.createElement('div');x.innerHTML=PAP.mensajes();return[[...x.querySelectorAll('h2')].map(e=>e.textContent),x.textContent]}"
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.6); h,t=g.evaluate(TX); ve('mensajes de la tarde: salir antes de las 6, y los de la noche quedan listos',h[0]=='WhatsApp: esta noche no se duerme ahí' and 'antes de las 6 de la tarde' in t and 'WhatsApp de noche: salgan ahora' in h,h)
        hora(g,'2026-12-28T21:00:00'); h,t=g.evaluate(TX); ve('mensajes de la noche: salir ahora, sin hablar de las 6 de la tarde',h[0]=='WhatsApp de noche: salgan ahora' and h[1]=='Megáfono de noche: salgan ahora' and 'las 6 de la tarde' not in t and 'las seis' not in t and 'Quien siga ahí, salga ahora' in t,h)
        g.evaluate("()=>{window.copia=t=>{window.ult=t}}"); g.click('.tabs [data-t=noche]'); g.click('#g-sen'); t=g.evaluate('()=>window.ult'); ve('el aviso por señales nombra el sector y la hora','Coquito Alto, cantón Esmeraldas, 21:00' in t and 'Hay señales' in t and 'salgan ahora' in t,t)
        g.select_option('#g-sec','Otro lugar'); g.click('#g-sen'); t=g.evaluate('()=>window.ult'); ve('sin sector, deja el espacio para escribirlo','[lugar], cantón' in t,t[:80]); fin(g)
    if que=='satelite':
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3); r=g.evaluate(VE); ve('completo',r['e']=='salir' and r['sin']==0,f"{r['p']} mm y {r['n']} mm"); fin(g)
        for f in(.5,.97):
            g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3,falla=f); r=g.evaluate(VE); ve(f'faltan {r["sin"]} lecturas: salir, y lo dice',r['e']=='salir' and r['sin']>20 and ('se llenan con el modelo' in r['m'] or r['mod']),f"{r['p']} mm. {r['m'][:150]}"); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3,xml=False); r=g.evaluate(VE); ve('no llega nada: decide con el modelo y lo dice',r['e']=='salir' and r['mod'] and 'El satélite no llegó' in r['m'],f"{r['p']} mm"); fin(g)
        g=abre('2027-01-12T16:05:00',mm=.05,ec=.02,falla=.5,om='caido'); r=g.evaluate(VE); ve('faltan horas y no hay modelo: nunca «Vigilar»',r['e']=='falta',r); fin(g)
        g=abre('2026-12-28T16:05:00',mm=0,ec=.05); r=g.evaluate(VE); ve('imagenes en blanco con modelo seco: es hora seca',r['sin']==0 and r['p']<2,r); fin(g)
        g=abre('2026-12-28T16:05:00',mm=0,ec=1.3); r=g.evaluate(VE); ve('imagenes en blanco con modelo lluvioso: cuentan como perdidas',r['sin']>100 and r['e']=='salir',f"{r['p']} mm"); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3,color=(120,60,200)); r=g.evaluate(VE); ve('color que no es de la NASA: no se inventa lluvia',(r['mod'] or r['sin']>100) and r['p']<110,f"{r['p']} mm"); fin(g)
        c=b.new_context(locale='es-EC',timezone_id='America/Guayaquil'); g=c.new_page(); g.er=[]; f=Falso('2026-12-28T16:05:00',mm=.8,ec=1.3,cuelga=True); f.instala(g); g.clock.install(time=f.n); g.goto(U); g.wait_for_timeout(800); s=0
        while s<120 and not g.evaluate(LISTO): g.clock.run_for(5000); s+=5
        r=g.evaluate(VE); ve(f'el satelite no contesta: sigue a los {s} segundos con el modelo',s<=60 and r['e']=='salir' and r['mod'],r); fin(g)
    if que=='pronostico':
        for om in('texto','absurdo','html','caido','corto'):
            g=abre('2027-01-12T16:05:00',mm=.05,om=om); r=g.evaluate(VE); ve(f'respuesta «{om}»: faltan datos, sin inventar',r['e']=='falta' and r['n'] is None and 'NaN' not in r['m'] and not g.evaluate('()=>window.mal'),r); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.05,om='caido'); r=g.evaluate(VE); ve('sin pronostico y con advertencia del INAMHI: preparar, y dice que falta un dato',r['e']=='preparar' and 'Falta el pronóstico' in r['b'] and 'no obliga' not in r['b'],r['b'][:260]); fin(g)
        g=abre('2026-12-28T16:05:00',mm=3,om='absurdo'); r=g.evaluate(VE); ve('sin pronostico pero con mas de 150 mm: salir',r['e']=='salir' and 150<r['p']<250,r); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3,ai=None); r=g.evaluate(VE); ve('llega un solo modelo europeo: lo dice','Solo llegó uno' in r['m'] and r['e']=='salir',r['m'][-200:]); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=None,ai=None,otros=1.3); r=g.evaluate(VE); ve('no llega ninguno europeo: usa los otros y lo dice','No llegaron los modelos europeos' in r['m'] and r['e']=='salir',r['m'][-260:]); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3); g.f.om='caido'; r=hora(g,'2026-12-28T17:30:00'); ve('se cae despues de leido: usa el guardado',r['e']=='salir' and r['n'] is not None,r); r=hora(g,'2026-12-28T19:40:00'); ve('y dice de que hora es','se leyó hoy a las 16:05' in r['m'],r['m'][-200:]); fin(g)
    if que=='firme':
        g=abre('2027-01-12T15:00:00',mm=.8,ec=1.3); r=g.evaluate(VE); ve('15:00: provisional',r['e']=='salir' and not g.evaluate('()=>Object.keys(E.dec).length'),r['t']); r=hora(g,'2027-01-12T15:30:00',ec=.2,ai=.1); ve('antes de las 16:00 si puede bajar',r['e']!='salir',r)
        r=hora(g,'2027-01-12T16:10:00',ec=1.3); ve('16:10: salir',r['e']=='salir',r); r=hora(g,'2027-01-12T20:00:00',ec=.1,ai=.1); ve('20:00, el pronostico bajo: sigue salir y explica',r['e']=='salir' and 'A las 16:10 los datos llegaron al límite' in r['b'],r['b'])
        r=hora(g,'2027-01-13T03:00:00'); ve('03:00: sigue',r['e']=='salir',r)
        g.click('.tabs [data-t=papeles]'); f=g.pdf(prefer_css_page_size=True,print_background=True); ve('la hoja para la plenaria entra en una pagina aun con esa nota','Se cumplió a las 16:10' in g.inner_text('#hoja') and len(re.findall(rb'/Type\s*/Page\b',f))==1,len(re.findall(rb'/Type\s*/Page\b',f))); g.click('.tabs [data-t=decidir]')
        g.evaluate("()=>document.querySelector('#f-p72').closest('details').open=true"); g.fill('#f-p72','5'); g.fill('#f-noche','2'); r=g.evaluate(VE); ve('lo medido a mano manda',r['e']=='vigilar',r); g.click('#f-borra'); r=g.evaluate(VE); ve('sin lo escrito a mano, vuelve a salir',r['e']=='salir',r); r=hora(g,'2027-01-13T08:10:00'); ve('08:10: decision nueva',r['e']!='salir',r); fin(g)
        g=abre('2027-01-12T17:00:00',mm=.8,ec=.2); r=g.evaluate(VE); ve('17:00: preparar o vigilar',r['e']!='salir',r); r=hora(g,'2027-01-12T21:00:00',ec=1.6,ai=1.6); ve('21:00, llega al limite ya de noche: no dice que ya debieron salir',r['e']=='salir' and r['t']=='Llegó al límite ya de noche',r['b'][:200]); r=hora(g,'2027-01-13T01:00:00',ec=.1,ai=.1); ve('01:00: sigue, con el mismo texto',r['e']=='salir' and r['t']=='Llegó al límite ya de noche',r['t']); fin(g)
        g=abre('2027-01-12T15:58:00',mm=.8,ec=1.3); g.clock.run_for(180000); g.wait_for_function(LISTO); ve('abierta desde antes: a las 16:00 recalcula sola',g.evaluate("()=>hhmm(RES.m.n)>='16:00'&&!!E.dec['0801']"),g.evaluate('()=>hhmm(RES.m.n)')); fin(g)
    if que=='botella':
        g=abre('2027-01-12T22:00:00',mm=.05,ec=.05); r=g.evaluate("()=>{pintaNoche();const n=document.querySelector('#g-sec').value,t=Date.now(),x=[],q=(...L)=>{botella()[n]=L.map(([m,v,z])=>({t:t-m*6e4,n:v,v:z||0}));guarda();pintaNoche();x.push(document.querySelector('#g-res .gran').textContent)};q([60,0],[5,29.6]);q([5,34]);q([150,4],[120,9],[50,20]);q([200,2],[10,35]);q([70,40],[10,12]);q([70,100,1],[10,8]);q([60,3],[30,9],[5,14]);q([400,0],[200,30],[170,40,1],[140,3],[110,5],[80,6],[50,7],[20,8]);return x}")
        ve('botella: 29,6 en 55 minutos ya es el limite',r[0]=='Saquen a todo el sector ahora',r); ve('botella: una sola lectura de 34 pregunta en cuanto tiempo',r[1]=='¿En cuánto tiempo cayó eso?',r); ve('botella: 11 mm en 70 minutos no alarma',r[2]=='Todavía no llega al límite',r); ve('botella: 33 mm entre dos lecturas separadas avisa',r[3].startswith('Pudo'),r); ve('botella: si baja de 40 a 12 se toma como vaciada, y suman 52',r[4].startswith('Pudo'),r); ve('botella: vaciada despues de 100',r[5].startswith('Pudo'),r); ve('botella: noche larga, vaciada y con poca lluvia despues',r[7]=='Todavía no llega al límite',r); ve('botella: 11 mm en 55 minutos, bien',r[6]=='Todavía no llega al límite',r); fin(g)
    if que=='hoja':
        for h,mm,ec,x,movil in(('2026-12-28T16:10:00',.8,1.3,0,0),('2026-12-29T00:40:00',.05,.1,0,0),('2026-12-28T16:10:00',.8,1.3,11,0),('2026-12-28T21:40:00',.8,1.3,20,0),('2026-12-28T16:10:00',.8,1.3,11,1)):
            g=abre(h,mm=mm,ec=ec)
            if movil: g.set_viewport_size({'width':390,'height':800})
            if x: g.evaluate("n=>{const S=sectores();for(let j=0;j<n;j++)S.push({n:DAT.falta[j]||'Barrio de prueba '+j,t:'c',q:'ladera',s:4,i:S[j%9].i.slice(0,3)});salva();delete cacheS[E.canton];elige(E.canton)}",x); g.wait_for_function(LISTO,timeout=40000)
            g.click('.tabs [data-t=papeles]'); k=g.evaluate("document.querySelector('#hoja .compacta').style.getPropertyValue('--k')"); n=len(re.findall(rb'/Type\s*/Page\b',g.pdf(prefer_css_page_size=True,print_background=True))); ancho=g.evaluate("document.documentElement.scrollWidth-innerWidth"); filas=g.evaluate("document.querySelectorAll('#hoja table')[1].rows.length-2")
            ve(f'hoja para la plenaria, {h[11:16]}, {filas} sectores{", telefono" if movil else ""}: una pagina',n==1 and filas==9+x and ancho<=0,f'{n} paginas, tamano {k}, sobra a lo ancho {ancho}'); fin(g)
    if que=='equipo':
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3,atraso=-30); ve('reloj del equipo atrasado un dia: avisa',g.is_visible('#rel-mal') and 'Revise la fecha' in g.inner_text('#rel-mal'),g.evaluate("()=>[relS,relP]")); g.click('.tabs [data-t=papeles]'); n=len(re.findall(rb'/Type\s*/Page\b',g.pdf(prefer_css_page_size=True,print_background=True))); ve('el aviso sale tambien en el papel, y la hoja sigue en una pagina',n==1 and g.is_visible('#rel-mal'),f'{n} paginas'); fin(g)
        g=abre('2026-12-28T16:05:00',mm=.8,ec=1.3); ve('reloj bien: no avisa',not g.is_visible('#rel-mal'))
        g.evaluate("()=>{for(const c of ['1301','0802','1308','0801','1303','0804'])elige(c)}"); g.wait_for_function(LISTO,timeout=60000); g.wait_for_timeout(1500); ve('cambiar rapido de canton: queda el ultimo',g.evaluate("()=>E.canton==='0804'&&DAT.c==='0804'&&RES.r.c==='0804'"),g.evaluate('()=>[E.canton,DAT.c,RES.r.c]'))
        g.click('.tabs [data-t=papeles]'); g.click('.docs nav button:has-text("ensaj")'); x=g.locator('#hoja [contenteditable]').first; x.click(); g.keyboard.type('CORREGIDO A MANO '); g.evaluate('()=>calcula(1)'); g.wait_for_function(LISTO,timeout=60000); ve('la lectura automatica no borra lo que se corrigio','CORREGIDO A MANO' in g.inner_text('#hoja') and 'datos más nuevos' in g.inner_text('#doc-a'),g.inner_text('#doc-a')); fin(g)
    b.close()
print('errores:',mal or 'ninguno')
