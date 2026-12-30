// ================= Arranque
// si la persona esta escribiendo, lo que trae el reloj no le borra lo escrito
let toco=0;const ocupado=()=>{const a=document.activeElement;return TAB==='papeles'&&toco||!!a&&a.matches('#t-gente input:not([type=checkbox]),#hoja [contenteditable]')};
function pintaTodo(solo){pintaDecidir();if(!DAT||DAT.c!==E.canton)return;if(solo&&ocupado()){if(TAB==='papeles')$('#doc-a').textContent='Hay datos más nuevos. Toque el nombre del papel para actualizarlo; se pierde lo que corrigió.';return}$('#ley-pais').hidden=DAT.c!=='0805';if(TAB==='gente')pintaGente();if(TAB==='noche')pintaNoche();if(TAB==='papeles')pintaPapeles();if(TAB==='prueba')pintaPrueba();if(TAB==='maquinas'){pintaTramos();dibuja()}}
function ir(t,d){TAB=t;for(const b of $$('.tabs button')){const s=b.dataset.t===t;b.setAttribute('aria-selected',s);b.tabIndex=s?0:-1;if(s){const p=b.parentElement,o=b.offsetLeft-p.offsetLeft;if(o<p.scrollLeft||o+b.offsetWidth>p.scrollLeft+p.clientWidth)p.scrollLeft=o-40}}for(const s of $$('main>section'))s.hidden=s.id!=='t-'+t;
  if(d)DOC=d;M.sel=-1;$('#ficha').hidden=true;if(M.ed){M.ed=null;cv.classList.remove('marca');barraEd()}
  if(t==='gente')$('#t-gente .mapa-z').prepend($('#mapa-caja'));if(t==='maquinas')$('#mapa-lugar2').append($('#mapa-caja'));pintaTodo();if(DAT&&(t==='gente'||t==='maquinas')){tam();t==='gente'?vistaIni():vistaTramos()}
  if(scrollY>$('.cab').offsetHeight)scrollTo(0,$('.cab').offsetHeight)}
async function elige(c){E.canton=c;guarda();$('#canton').value=c;M.avV='';aVisor();M.sel=-1;M.abierto=null;M.tramo=-1;M.ed=null;cv.classList.remove('marca');barraEd();$('#ficha').hidden=true;const p=calcula();let d;try{d=await abrir(c)}catch(e){falla('No se pudo abrir el mapa de este cantón.');return p}if(E.canton!==c)return;DAT=d;pintaTodo();if(TAB==='gente'||TAB==='maquinas'){tam();TAB==='gente'?vistaIni():vistaTramos()}await p}
// el visor publico, o el que la institucion haya puesto junto a su propio tablero
let VISOR='https://pedrolozano120.github.io/antes-de-oscurecer/visor/';const aVisor=()=>{for(const a of $$('.a-visor'))a.href=`${VISOR}#c=${E.canton}`};
if(/^https?:$/.test(location.protocol)&&!location.href.startsWith('https://pedrolozano120.github.io/'))fetch('visor/',{method:'HEAD',redirect:'error'}).then(r=>{if(r.ok){VISOR=new URL('visor/',location.href).href;aVisor()}}).catch(()=>{});
$('#canton').innerHTML=['Esmeraldas','Manabí'].map(p=>`<optgroup label="${p}">${CAN.filter(a=>a.pr===p).sort((a,b)=>a.n.localeCompare(b.n,'es')).map(a=>`<option value="${a.c}">${esc(a.n)}</option>`).join('')}</optgroup>`).join('');
const sinRep=()=>{if(REP){REP=null;olvida29()}};
$('#canton').onchange=e=>{sinRep();elige(e.target.value)};
$('.tabs').addEventListener('click',e=>{const b=e.target.closest('[data-t]');if(b)ir(b.dataset.t)});
$('.tabs').addEventListener('keydown',e=>{const k={ArrowRight:1,ArrowLeft:-1}[e.key];if(!k)return;const B=$$('.tabs button'),i=(B.findIndex(b=>b.dataset.t===TAB)+k+B.length)%B.length;ir(B[i].dataset.t);B[i].focus()});
document.addEventListener('click',e=>{const b=e.target.closest('[data-ir]');if(b){ir(b.dataset.ir,b.dataset.doc);const o=b.dataset.a&&$('#'+b.dataset.a);if(o)o.scrollIntoView();return}if(e.target.id==='b-hoy'){sinRep();calcula()}if(e.target.id==='b-recarga')location.reload();if(e.target.id==='b-nueva')(async()=>{try{for(const k of await caches.keys())if(k.startsWith('ado-'))await caches.delete(k)}catch(x){}location.reload()})()});
for(const[i,k]of[['f-orden','orden'],['f-aviso','aviso']])$('#'+i).onchange=e=>{const d=hoyK(momentos()),c=E.canton;E.marc[c]={...(E.marc[c]&&E.marc[c].d===d?E.marc[c]:{}),d,[k]:e.target.checked};guarda();pintaDecidir()};
for(const[i,k]of[['f-p72','p72'],['f-noche','noche']])$('#'+i).addEventListener('input',e=>{const d=hoyK(momentos()),c=E.canton,x=e.target.value,v=x===''?null:num(+x,0,+e.target.max);$('#man-av').textContent=(x===''&&!e.target.validity.badInput)||v!=null?'':`Ese número no puede ser. Escriba de 0 a ${e.target.max}.`;E.man[c]={...(E.man[c]&&E.man[c].d===d?E.man[c]:{}),d,[k]:v};guarda();pintaDecidir()});
$('#f-borra').onclick=()=>{delete E.man[E.canton];$('#f-p72').value=$('#f-noche').value=$('#man-av').textContent='';guarda();pintaDecidir()};
$('#b-29').onclick=los29;$('#p-29').value=E.prov||'';$('#p-29').onchange=e=>{E.prov=e.target.value;guarda();pinta29()};$('#b-29p').onclick=()=>{ir('papeles','cantones');setTimeout(()=>window.print(),150)};
$('#tabla29').addEventListener('click',e=>{const f=e.target.closest('[data-c]');if(f){sinRep();elige(f.dataset.c);scrollTo({top:0,behavior:'smooth'})}});$('#tabla29').addEventListener('keydown',e=>{if(e.key==='Enter'){const f=e.target.closest('[data-c]');if(f)f.click()}});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{if(TAB==='gente'||TAB==='maquinas')tam();if(RES&&TAB==='decidir')franja(RES.r,RES.m);if(TAB==='prueba')dispersa()},120)});
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{colores();dibuja()});
// lo que llega del visor en la direccion: #c=canton&n=nombre&s=codigos. Todo se comprueba, y el sector llega marcado en el mapa para que la persona lo revise
const deDir=()=>{const q=new URLSearchParams(location.hash.slice(1)),c=q.get('c');return can(c)?{c,t:q.get('t')==='rio'?'río':'',n:texto(q.get('n')||'',52),K:(q.get('s')||'').split('.',800).filter(k=>/^\d{11}$/.test(k))}:null};
async function llega(d){if(!d)return;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}sinRep();if(d.c!==E.canton)elige(d.c);if(!d.n||!d.K.length)return;
  for(let i=0;i<200&&(!DAT||DAT.c!==d.c);i++)await new Promise(r=>setTimeout(r,100));if(!DAT||DAT.c!==d.c||E.canton!==d.c)return;
  const I=[...new Set(d.K.map(k=>DAT.ix.get(d.c+k)).filter(i=>i!=null&&DAT.p[i]>0))],S=sectores();let n=d.n,k=2;while(S.some(s=>s.n===n))n=`${d.n} ${k++}`;
  ir('gente');if(!I.length){M.avV=`Las manzanas de «${d.n}» que mandó el visor no están en este mapa. Márquelas aquí abajo.`;pintaGente();return}
  empieza({n,i:I,r:0,t:d.t,q:'Elegido en el visor',av:'Viene del visor. Revise el mapa: un toque quita o agrega una manzana. Se guarda solo si toca «Listo».'});encuadra(I,700)}
addEventListener('hashchange',()=>llega(deDir()));
{const d=deDir();if(d)E.canton=d.c;colores();ir('decidir');elige(E.canton);llega(d)}for(const t of['click','change','input','keydown','pointerdown','pointermove','pointerup'])addEventListener(t,e=>{if(!DAT&&e.target.closest&&e.target.closest('#t-gente,#t-maquinas,#t-papeles'))e.stopPropagation()},true);window.ADO=1;
// cada minuto se mueve el reloj. La lluvia se vuelve a leer cada 30 minutos, cada 5 si falto algo, y justo al pasar las 08:00, las 16:00 y las 18:00
const tramo=()=>{const m=momentos();return m.d0+(m.n>=m.n0?2:m.n>=m.t16?1:0)};let TR=tramo(),vistoV=0;
function pulso(){reloj();if(Date.now()-vistoV>12*H)buscaVersion();if(TAB==='noche'&&DAT&&DAT.c===E.canton)pintaLect();if(REP||cargando||!RES)return;const t=tramo(),falto=satE||proE||RES.r.sin>7||RES.r.corto;if(t===TR&&Date.now()-leido<(falto?5:30)*6e4)return;TR=t;if(T29&&TAB==='decidir')los29().finally(()=>calcula(1));else calcula(1)}
setInterval(pulso,6e4);document.addEventListener('visibilitychange',()=>{if(!document.hidden)pulso()});addEventListener('online',()=>{if(!REP&&!cargando)calcula(1)});
// si el tablero esta abierto en dos pestañas, lo que se anota en una llega a la otra
addEventListener('storage',e=>{if(e.key!==CL&&e.key!==null)return;const j=limpia(lectura(e.newValue)),c=E.canton,mio=M.ed?E.sect[c]:null;Object.assign(E,j);E.canton=c;if(mio)E.sect[c]=mio;else{for(const k in cacheS)delete cacheS[k];M.abierto=null}pintaTodo()});
// ---- la version, la copia que abre sin internet y el aviso si alguien mete el tablero dentro de otra pagina
const CASA='https://pedrolozano120.github.io/antes-de-oscurecer/',VER=$('meta[name=version]').content,enCasa=location.href.startsWith(CASA);
const masNueva=(a,b)=>{const x=a.split('.').map(Number),y=b.split('.').map(Number);for(let i=0;i<3;i++){const d=(x[i]||0)-(y[i]||0);if(d)return d>0}return false};
async function buscaVersion(){vistoV=Date.now();if(navigator.onLine===false)return;try{const j=obj(await(await pide(CASA+'version.json',10,{cache:'no-store'})).json()),v=typeof j.v==='string'&&/^\d{1,3}(\.\d{1,3}){1,2}$/.test(j.v)?j.v:'';if(!v||!masNueva(v,VER))return;
  $('#nueva').hidden=false;$('#nueva').innerHTML=`<b>Hay una versión más nueva: la ${v}${DIA.test(j.fecha)?`, del ${diaT(j.fecha)}`:''}.</b> ${esc(texto(j.nota,300))} ${enCasa?'<button class="btn peq" id="b-nueva">Actualizar</button>':`<a href="${CASA}" target="_blank" rel="noopener">Abrirla</a>`}`}catch(e){}}
if(self!==top)$('#marco').hidden=false;
let inst=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();inst=e;$('#b-inst').hidden=false});$('#b-inst').onclick=()=>{$('#b-inst').hidden=true;if(inst)inst.prompt();inst=null};
if(/^https?:$/.test(location.protocol)){for(const[r,h]of[['manifest','manifest.webmanifest'],['apple-touch-icon','icono-192.png']]){const l=document.createElement('link');l.rel=r;l.href=h;document.head.append(l)}if(navigator.serviceWorker)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))}
buscaVersion();
