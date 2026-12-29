# Limites y mapas para imprimir, sin internet.  mapas.py limites: 29 cantones, parroquias, gente y bordes.  mapas.py esmeraldas | manabi: los mapas para imprimir
import sys,re,time
from playwright.sync_api import sync_playwright
from comun import pagina
U=pagina(); que=sys.argv[1]; t0=time.time()
RED="""async()=>{await abreLim();const mal=[],A=LIM.A.map(q=>q.a),ini=r=>r<0?A[~r].slice(-2):A[r].slice(0,2),fin=r=>r<0?A[~r].slice(0,2):A[r].slice(-2),ig=(a,b)=>a[0]===b[0]&&a[1]===b[1];
 const area=R=>R.reduce((s,r)=>{let v=0;for(const q of r){const a=q<0?A[~q]:A[q],n=a.length;for(let i=2;i<n;i+=2)v+=(q<0?-1:1)*(a[i-2]*a[i+1]-a[i]*a[i-1])}return s+v/2},0)/1e6;
 for(const z of[...LIM.P,...LIM.C])for(const r of z.R)r.forEach((q,i)=>{if(!ig(fin(q),ini(r[(i+1)%r.length])))mal.push('borde abierto en '+z.n)});
 let gente=0,otro=0,fuera=0,parr=0;for(const c of CAN){const D=await abrir(c.c),q=LIM.de.get(c.c),S=q.P.map(()=>0);parr+=q.P.length;if(D.pa.length!==D.id.length)mal.push(c.n+': manzanas sin parroquia');
  D.pa.forEach((k,i)=>{if(!q.P[k]){mal.push(c.n+': parroquia que no existe');return}S[k]+=D.p[i];const x=D.px[i]+D.x0,y=D.py[i]+D.y0-1e7;if(!dentro(q.P[k].R,x,y))D.fu.has(i)?otro++:fuera++});
  q.P.forEach((p,k)=>{if(S[k]!==p.p)mal.push(`${c.n}, ${p.n}: ${S[k]} personas en vez de ${p.p}`)});const s=q.P.reduce((a,p)=>a+p.p,0),m=q.P.reduce((a,p)=>a+p.m,0);gente+=s;if(s!==c.pob)mal.push(c.n+': las parroquias suman '+s+' y el canton '+c.pob);if(m!==c.m[2])mal.push(c.n+': peligro mayor '+m+' y '+c.m[2]);
  const a=Math.abs(area(q.R)),b=q.P.reduce((v,p)=>v+Math.abs(area(p.R)),0);if(Math.abs(a-b)>.01)mal.push(c.n+': superficie '+a.toFixed(2)+' y '+b.toFixed(2))}
 return{mal,gente,otro,fuera,parr}}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',headless=True); g=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil').new_page(); g.set_default_timeout(20000); er=[]; g.on('pageerror',lambda e:er.append('EXC '+str(e)+str(e.stack)[:300]))
    g.route('**/*',lambda r:r.continue_() if r.request.url==U or r.request.url.startswith('file:') else r.abort()); g.goto(U); g.wait_for_function("()=>typeof DAT!=='undefined'&&DAT&&DAT.c===E.canton"); g.context.set_offline(True)
    if que=='limites':
        R=g.evaluate(RED); print(R['parr'],'parroquias,',R['gente'],'personas; manzanas o localidades que el limite deja en otro canton:',R['otro'],'; fuera de su linea:',R['fuera']); er+=R['mal'][:9]
        if R['parr']!=169 or R['gente']!=2114300 or R['fuera']>12: er.append('no son 169 parroquias, no suman 2 114 300 personas o hay manzanas fuera de su parroquia')
        g.click('.tabs [data-t=gente]')      # al abrir se ve un poblado, y el boton de encuadre muestra el canton entero
        V=g.evaluate("async()=>{const ve=()=>{const a=MP(0,0),b=MP(M.w,M.h);let n=0,f=0;DAT.id.forEach((_,i)=>{const x=DAT.px[i],y=DAT.py[i];if(x>a[0]&&x<b[0]&&y<a[1]&&y>b[1])n+=!!DAT.P[i];else f+=DAT.p[i]});return[n,f]},R=[];for(const c of CAN){await elige(c.c);const n=ve()[0];document.querySelector('#z-tod').click();R.push([c.n,n,ve()[1]])}return R}")
        print('manzanas a la vista al abrir, de',min(v[1] for v in V),'a',max(v[1] for v in V)); er+=[f'{n}: al abrir solo se ven {v} manzanas' for n,v,_ in V if v<15]+[f'{n}: el boton no muestra el canton entero' for n,_,f in V if f]
        for c in('0801','0805','1312'):
            g.evaluate("async c=>{await elige(c)}",c); g.wait_for_function("c=>DAT.c===c",arg=c); q=g.evaluate("()=>{const i=DAT.p.reduce((m,v,j)=>DAT.P[j]&&v>DAT.p[m]&&!DAT.fu.has(j)?j:m,DAT.P.findIndex(x=>x));encuadra([i],900);const[a,b]=PX(DAT.px[i],DAT.py[i]);return[a,b,parr(i).n]}"); g.wait_for_timeout(250); bx=g.locator('#mapa').bounding_box(); g.mouse.click(bx['x']+q[0],bx['y']+q[1]); g.wait_for_timeout(150); t=g.inner_text('.mapa-c' if g.locator('.mapa-c').count() else 'body'); print(c,'toque ->','Parroquia '+q[2],'sí' if q[2] in t else 'NO'); er+=[] if q[2] in t else [f'{c}: al tocar no dice la parroquia']
    else:
        g.click('.tabs [data-t=papeles]'); nh=0; MAL=re.compile(r'NaN|undefined|Infinity|\[object')
        def mira(n):
            global nh; g.wait_for_selector('#hoja .lamina svg'); h=g.evaluate("()=>{const s=document.querySelector('#hoja .lamina svg'),v=s.viewBox.baseVal,T=[...s.querySelectorAll('text')].map(t=>t.textContent);return[s.outerHTML,v.width,v.height,T.find(t=>/^1:/.test(t))||'',T.join(' ')]}"); nh+=1
            if MAL.search(h[0]): er.append(f'{n}: dato vacío {MAL.search(h[0]).group()}')
            if not h[3] or 'CONALI' not in h[4] or h[1]<h[2]: er.append(f'{n}: sin escala, sin fuente o mal formato')
            return h[3]
        C=g.evaluate("q=>CAN.filter(c=>c.pr.normalize('NFD').toLowerCase().startsWith(q.slice(0,4))).map(c=>[c.c,c.n])",que); k0=C[0][0]; g.evaluate("async c=>{await elige(c)}",k0); g.click('.tabs [data-t=papeles]'); g.click('#doc-n [data-d=m_prov]'); print('provincia',mira('provincia'),len(C),'cantones')
        for c,n in C:
            g.evaluate("async c=>{await elige(c)}",c); g.click('.tabs [data-t=papeles]'); g.click('#doc-n [data-d=m_canton]'); g.wait_for_function("c=>DAT.c===c&&document.querySelector('#hoja .lamina svg')",arg=c); e=mira(n); g.click('#doc-n [data-d=m_pob]'); k=g.locator('#lam-p option').count(); L=[]
            for i in range(min(k,3 if que=='esmeraldas' else 2)): g.select_option('#lam-p',str(i)); L.append(mira(f'{n}, poblado {i+1}'))
            print(n,e,'| poblados',k,L)
        for c,d in((k0,'m_prov'),(k0,'m_canton'),(k0,'m_pob')):
            g.evaluate("async c=>{await elige(c)}",c); g.click('.tabs [data-t=papeles]'); g.click(f'#doc-n [data-d={d}]'); g.wait_for_selector('#hoja .lamina svg'); f=g.pdf(prefer_css_page_size=True,print_background=True); n=len(re.findall(rb'/Type\s*/Page\b',f)); m=re.search(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)',f); w,h=[round(float(x)/72*25.4) for x in m.groups()]; print(d,n,'hoja',w,'x',h,'mm'); er+=[] if (n,w,h)==(1,420,297) else [f'{d}: {n} hojas de {w} x {h} mm']
        print(nh,'mapas dibujados')
    print(round(time.time()-t0),'s; errores',er[:6] or 'ninguno'); b.close(); sys.exit(bool(er))
