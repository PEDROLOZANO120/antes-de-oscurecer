// ================= Arranque
MAM.forEach((m,i)=>{});botonesZ($('[data-z=agua]'),MA,encuadraAgua);botonesZ($('[data-z=lluvia]'),ML);botonesZ($('[data-z=am]'),MAM[0]);botonesZ($('[data-z=gente]'),MG,m=>{const i=DAT.p.indexOf(Math.max(...DAT.p));m.caja([DAT.px[i]-1500,DAT.py[i]-1500,DAT.px[i]+1500,DAT.py[i]+1500])});
let pidiendo='';
async function elige(c){if(!CAN.some(a=>a.c===c))return;pidiendo=c;para();$('#canton').value=c;$('#carga').hidden=false;let D;try{D=await abrir(c)}catch(e){$('#carga').textContent=navigator.onLine===false?'Sin internet: ese cantón no está guardado en este equipo.':'No se pudo abrir el cantón. Pruebe otra vez.';if(DAT){$('#canton').value=DAT.c;setTimeout(()=>{$('#carga').hidden=true;$('#carga').textContent='Abriendo el cantón…'},4e3)}return}
  if(pidiendo!==c)return;$('#carga').hidden=true;const otro=!DAT||DAT.c!==c;DAT=D;try{history.replaceState(null,'','#c='+c);localStorage.setItem('visor_canton',c)}catch(e){}$('#al-tablero').href=CASA+'#c='+c;document.title=`${D.n} · Visor de Manabí y Esmeraldas`;
  if(otro){A.an=-1;A.dia=-1;A.vd='';if(A.m!=='sube')A.m='sube';P.sel=-1;P.S.clear();P.multi=0;P.mk=null;P.ac='';RE.n=12;$('#g-bus').value='';MA.entero();A.ini=[MA.v.cx,MA.v.cy,MA.v.k].join();MAM[0].entero();MG.entero()}
  titular();pintaAgua();pintaAnios();pintaAmenazas();pintaGente();pintaReportes();pintaParr();pintaDesc();pintaLluvia();$$('main>section').forEach(pega)}
$('#canton').onchange=e=>elige(e.target.value);
const irA=s=>{const e=$('#'+s);if(e)s==='agua'?scrollTo(0,0):e.scrollIntoView()};
$('.tabs').addEventListener('click',e=>{const b=e.target.closest('[data-s]');if(b)irA(b.dataset.s)});document.addEventListener('click',e=>{const b=e.target.closest('[data-ir]');if(b)irA(b.dataset.ir)});
// la parte que esta debajo de la barra es la que se marca
let vt=0;function marcaParte(){vt=0;const S=$$('section[id]'),s=innerHeight+scrollY>=document.documentElement.scrollHeight-6?S.at(-1):S.find(s=>s.getBoundingClientRect().bottom>112)||S[0];$$('.tabs button').forEach(b=>{const a=b.dataset.s===s.id;if(a!==(b.getAttribute('aria-current')==='true')){b.setAttribute('aria-current',a);if(a){const p=b.parentElement;p.scrollTo({left:b.offsetLeft-p.clientWidth/2+b.offsetWidth/2})}}})}
addEventListener('scroll',()=>{vt=vt||requestAnimationFrame(marcaParte)},{passive:true});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{MAPAS.forEach(m=>m.dibuja());if(DAT){lineaT();chicosD(DAT);verAm(AM.ver)}},140)});
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{colores();if(DAT){pintaAgua();chicosD(DAT)}MAPAS.forEach(m=>m.dibuja())});
addEventListener('hashchange',()=>{const c=(location.hash.match(/c=(\d{4})/)||[])[1];if(c&&(!DAT||DAT.c!==c))elige(c)});
(async()=>{colores();try{await abreComun()}catch(e){falla('No se pudieron leer los datos.');return}
  $('#canton').innerHTML=['Esmeraldas','Manabí'].map(p=>`<optgroup label="${p}">${CAN.filter(a=>a.pr===p).sort((a,b)=>a.n.localeCompare(b.n,'es')).map(a=>`<option value="${a.c}">${esc(a.n)}</option>`).join('')}</optgroup>`).join('');
  let c=(location.hash.match(/c=(\d{4})/)||[])[1];if(!c)try{c=localStorage.getItem('visor_canton')}catch(e){}if(!CAN.some(a=>a.c===c))c='1315';ML.entero();await elige(c);marcaParte();window.LISTO=1;lluvia();setInterval(()=>{if(!document.hidden&&Date.now()-LLU.h>H)lluvia()},3e5)})();
if(/^https?:$/.test(location.protocol)&&navigator.serviceWorker&&!EMB)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
window.VISOR=1;
