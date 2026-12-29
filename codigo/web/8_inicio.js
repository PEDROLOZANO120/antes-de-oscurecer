// ================= Arranque
function pintaTodo(){pintaDecidir();if(!DAT||DAT.c!==E.canton)return;$('#ley-pais').hidden=DAT.c!=='0805';if(TAB==='gente')pintaGente();if(TAB==='noche')pintaNoche();if(TAB==='papeles')pintaPapeles();if(TAB==='prueba')pintaPrueba();if(TAB==='maquinas'){pintaTramos();dibuja()}}
function ir(t,d){TAB=t;for(const b of $$('.tabs button')){const s=b.dataset.t===t;b.setAttribute('aria-selected',s);b.tabIndex=s?0:-1;if(s){const p=b.parentElement,o=b.offsetLeft-p.offsetLeft;if(o<p.scrollLeft||o+b.offsetWidth>p.scrollLeft+p.clientWidth)p.scrollLeft=o-40}}for(const s of $$('main>section'))s.hidden=s.id!=='t-'+t;
  if(d)DOC=d;M.sel=-1;$('#ficha').hidden=true;if(M.ed){M.ed=null;cv.classList.remove('marca');barraEd()}
  if(t==='gente')$('#t-gente .mapa-z').prepend($('#mapa-caja'));if(t==='maquinas')$('#mapa-lugar2').append($('#mapa-caja'));pintaTodo();if(t==='gente'||t==='maquinas'){tam();t==='gente'?vistaIni():vistaTramos()}
  if(scrollY>$('.cab').offsetHeight)scrollTo(0,$('.cab').offsetHeight)}
async function elige(c){E.canton=c;guarda();$('#canton').value=c;M.sel=-1;M.abierto=null;M.tramo=-1;M.ed=null;cv.classList.remove('marca');barraEd();$('#ficha').hidden=true;const p=calcula();DAT=await abrir(c);if(E.canton!==c)return;pintaTodo();if(TAB==='gente'||TAB==='maquinas'){tam();TAB==='gente'?vistaIni():vistaTramos()}await p}
$('#canton').innerHTML=['Esmeraldas','Manabí'].map(p=>`<optgroup label="${p}">${CAN.filter(a=>a.pr===p).sort((a,b)=>a.n.localeCompare(b.n,'es')).map(a=>`<option value="${a.c}">${esc(a.n)}</option>`).join('')}</optgroup>`).join('');
$('#canton').onchange=e=>{REP=null;elige(e.target.value)};
$('.tabs').addEventListener('click',e=>{const b=e.target.closest('[data-t]');if(b)ir(b.dataset.t)});
$('.tabs').addEventListener('keydown',e=>{const k={ArrowRight:1,ArrowLeft:-1}[e.key];if(!k)return;const B=$$('.tabs button'),i=(B.findIndex(b=>b.dataset.t===TAB)+k+B.length)%B.length;ir(B[i].dataset.t);B[i].focus()});
document.addEventListener('click',e=>{const b=e.target.closest('[data-ir]');if(b){ir(b.dataset.ir,b.dataset.doc);if(b.dataset.a)$('#'+b.dataset.a).scrollIntoView();return}if(e.target.id==='b-hoy'){REP=null;calcula()}});
for(const[i,k]of[['f-orden','orden'],['f-aviso','aviso']])$('#'+i).onchange=e=>{const d=hoyK(momentos()),c=E.canton;E.marc[c]={...(E.marc[c]&&E.marc[c].d===d?E.marc[c]:{}),d,[k]:e.target.checked};guarda();pintaDecidir()};
for(const[i,k]of[['f-p72','p72'],['f-noche','noche']])$('#'+i).addEventListener('input',e=>{const d=hoyK(momentos()),c=E.canton,v=e.target.value===''?null:Math.max(0,+e.target.value);E.man[c]={...(E.man[c]&&E.man[c].d===d?E.man[c]:{}),d,[k]:v};guarda();pintaDecidir()});
$('#f-borra').onclick=()=>{delete E.man[E.canton];$('#f-p72').value=$('#f-noche').value='';guarda();pintaDecidir()};
$('#b-29').onclick=los29;$('#p-29').value=E.prov||'';$('#p-29').onchange=e=>{E.prov=e.target.value;guarda();pinta29()};$('#b-29p').onclick=()=>{ir('papeles','cantones');setTimeout(()=>window.print(),150)};
$('#tabla29').addEventListener('click',e=>{const f=e.target.closest('[data-c]');if(f){REP=null;elige(f.dataset.c);scrollTo({top:0,behavior:'smooth'})}});$('#tabla29').addEventListener('keydown',e=>{if(e.key==='Enter'){const f=e.target.closest('[data-c]');if(f)f.click()}});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{if(TAB==='gente'||TAB==='maquinas')tam();if(RES&&TAB==='decidir')franja(RES.r,RES.m);if(TAB==='prueba')dispersa()},120)});
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{colores();dibuja()});
colores();ir('decidir');elige(E.canton);
// se vuelve a leer cada 30 minutos mientras este abierto; el reloj, cada minuto
setInterval(()=>{if(!REP)calcula()},30*6e4);setInterval(reloj,6e4);document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!REP&&RES&&Date.now()-RES.m.n>20*6e4)calcula()});
// si el tablero esta abierto en dos pestañas, lo que se anota en una llega a la otra
addEventListener('storage',e=>{if(e.key!==CL||!e.newValue)return;let j;try{j=JSON.parse(e.newValue)}catch(x){return}const c=E.canton,mio=M.ed?E.sect[c]:null;Object.assign(E,j);E.canton=c;if(mio)E.sect[c]=mio;else{for(const k in cacheS)delete cacheS[k];M.abierto=null}pintaTodo()});
