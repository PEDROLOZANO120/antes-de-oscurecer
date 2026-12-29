'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const lee=id=>JSON.parse($('#'+id).textContent),PAQ=lee('paq'),CAN=lee('can'),CMAP=lee('cmap'),PRU=lee('pru');
const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const nf=(v,d=0)=>v==null||!isFinite(v)?'—':Number(v).toLocaleString('es-EC',{minimumFractionDigits:d,maximumFractionDigits:d});
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const H=36e5,EC=-5*H,DIAS=['domingo','lunes','martes','miércoles','jueves','viernes','sábado'],MES=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
const L=ms=>new Date(ms+EC),dos=n=>String(n).padStart(2,'0'),hhmm=ms=>{const d=L(ms);return dos(d.getUTCHours())+':'+dos(d.getUTCMinutes())};
const fecha=(ms,corta)=>{const d=L(ms);return corta?DIAS[d.getUTCDay()].slice(0,3)+' '+d.getUTCDate():DIAS[d.getUTCDay()]+' '+d.getUTCDate()+' de '+MES[d.getUTCMonth()]};
const iso=ms=>new Date(ms).toISOString().slice(0,19)+'Z',ymd=ms=>new Date(ms+EC).toISOString().slice(0,10);
const pl=(n,u,v)=>nf(n)+' '+(Math.round(n)===1?u:v);
const ICO={salir:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 23 21H1z" fill="currentColor"/><path d="M12 9v6M12 17.200v1.600" stroke="var(--papel)" stroke-width="2.400" stroke-linecap="round" class="hueco"/></svg>',
preparar:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 1.500 22.500 12 12 22.500 1.500 12z" fill="currentColor"/><path d="M12 7v5l3.200 2" stroke="var(--papel)" stroke-width="2.200" stroke-linecap="round" fill="none" class="hueco"/></svg>',
vigilar:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M1.500 12S5.500 5 12 5s10.500 7 10.500 7-4 7-10.500 7S1.500 12 1.500 12z" fill="none" stroke="currentColor" stroke-width="2.200"/><circle cx="12" cy="12" r="3.600" fill="currentColor"/></svg>',
falta:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="2.200"/><path d="M12 6.500V12l4 2.500" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" fill="none"/></svg>'};
const NOM={salir:'Salir antes de oscurecer',preparar:'Preparar la salida',vigilar:'Vigilar',falta:'Faltan datos'},ORD={salir:3,preparar:2,vigilar:1,falta:0};
const est=e=>`<span class="est ${e}">${ICO[e]}<span>${NOM[e].replace(/^(Salir|Preparar)(.*)$/,'$1<span class="lg">$2</span>')}</span></span>`;

// ---- lo que se guarda en este navegador
const CL='antes_de_oscurecer_v1';let E={canton:'0801',sect:{},alb:{},marc:{},man:{},bot:{},reg:{}};
try{Object.assign(E,JSON.parse(localStorage.getItem(CL)||'{}'))}catch(e){}
// se guarda al instante: una lectura de madrugada no se pierde porque alguien cerro la pagina. Si no hay espacio, se sacrifica la lluvia guardada
const guarda=()=>{const j=JSON.stringify(E);let ok=1;try{localStorage.setItem(CL,j)}catch(e){try{localStorage.removeItem('ado_sat');localStorage.removeItem('ado_pro');localStorage.setItem(CL,j)}catch(x){ok=0}}$('#nosave').hidden=!!ok};
const can=c=>CAN.find(a=>a.c===c);if(!can(E.canton))E.canton='0801';

// ---- datos del canton
let DAT=null;const cacheD={},infla=async s=>JSON.parse(await new Response(new Blob([Uint8Array.from(atob(s),x=>x.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
async function abrir(c){
  if(cacheD[c])return cacheD[c];
  const[D,G]=await Promise.all([infla(PAQ[c]),abreLim()]);D.ox=-D.x0;D.oy=1e7-D.y0;D.PQ=G.de.get(c).P;D.pa=G.M[c][0];D.fu=new Map(G.M[c][1]);D.lab=D.lab.filter(l=>!/^(parroquia|cant[oó]n|provincia) /i.test(l[0]));
  const ab=(v,o)=>{const a=new Int32Array(v.length-o);let x=0,y=0;for(let i=o;i<v.length;i+=2){x+=v[i];y+=v[i+1];a[i-o]=x;a[i-o+1]=y}return a};
  D.P=D.pol.map(v=>v?ab(v,0):null);D.B=D.P.map((a,i)=>{if(!a)return null;let q=[1e9,1e9,-1e9,-1e9];for(let j=0;j<a.length;j+=2){q[0]=Math.min(q[0],a[j]);q[1]=Math.min(q[1],a[j+1]);q[2]=Math.max(q[2],a[j]);q[3]=Math.max(q[3],a[j+1])}return q});
  D.LN=D.ln.map(v=>({k:v[0],a:ab(v,1)}));D.ix=new Map(D.id.map((k,i)=>[k,i]));delete D.pol;delete D.ln;secar(D);return cacheD[c]=D}
function aGeo(x,y){const a=6378137,f=1/298.257223563,k0=.9996,e2=f*(2-f),r=Math.sqrt(1-e2),e1=(1-r)/(1+r),ep=e2/(1-e2);x+=DAT.x0-5e5;y+=DAT.y0-1e7;
  const mu=y/k0/(a*(1-e2/4-3*e2*e2/64-5*e2**3/256)),p=mu+(1.5*e1-27*e1**3/32)*Math.sin(2*mu)+(21*e1*e1/16-55*e1**4/32)*Math.sin(4*mu)+151*e1**3/96*Math.sin(6*mu),s=Math.sin(p),C=ep*Math.cos(p)**2,T=Math.tan(p)**2,N=a/Math.sqrt(1-e2*s*s),R=a*(1-e2)/(1-e2*s*s)**1.5,D=x/(N*k0);
  return[(p-N*Math.tan(p)/R*(D*D/2-(5+3*T+10*C-4*C*C-9*ep)*D**4/24))*180/Math.PI,-81+(D-(1+2*T+C)*D**3/6)/Math.cos(p)*180/Math.PI]}
const gmap=(x,y)=>{const[la,lo]=aGeo(x,y);return`https://www.google.com/maps/search/?api=1&query=${la.toFixed(5)},${lo.toFixed(5)}`};
function sol(lat,lon,ms){const R=Math.PI/180,d=L(ms),N=(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-Date.UTC(d.getUTCFullYear(),0,1))/864e5,g=2*Math.PI/365*(N+.5),c=Math.cos,s=Math.sin,eq=229.18*(.000075+.001868*c(g)-.032077*s(g)-.014615*c(2*g)-.040849*s(2*g)),de=.006918-.399912*c(g)+.070257*s(g)-.006758*c(2*g)+.000907*s(2*g)-.002697*c(3*g)+.00148*s(3*g),ha=Math.acos(c(90.833*R)/(c(lat*R)*c(de))-Math.tan(lat*R)*Math.tan(de))/R,m=420-4*lon-eq;const d0=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-EC;return[d0+(m-4*ha)*6e4,d0+(m+4*ha)*6e4]}

// ---- momentos: la decision es a las 16:00; la noche va de 18:00 a 08:00
let REP=null;
function momentos(){const n=REP?REP.t:Date.now(),d=L(n),d0=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-EC,t16=d0+16*H;return{n,d0,t16,ini:(n<t16?t16:n)-72*H,n0:d0+18*H,n1:d0+32*H}}

// ---- lluvia que ya cayo: IMERG de la NASA, imagen de 24x35 celdas cada media hora
const CEL=[...new Set(CAN.flatMap(a=>a.z.map(z=>z[0]*24+z[1])))],CI=new Map(CEL.map((c,i)=>[c,i])),COL=new Map(CMAP.map(a=>[a[0]<<16|a[1]<<8|a[2],a[3]]));
let SAT={},satH=null,satE='',satP=0;
try{const s=JSON.parse(localStorage.getItem('ado_sat')||'{}');if(s.n===CEL.length)for(const t in s.d)if(+t>Date.now()-12*24*H)SAT[t]=s.d[t]}catch(e){}
const GI='https://gibs.earthdata.nasa.gov/',WM=GI+'wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=IMERG_Precipitation_Rate_30min&STYLES=&FORMAT=image/png&TRANSPARENT=TRUE&SRS=EPSG:4326&BBOX=-81.2,-2,-78.8,1.5&WIDTH=24&HEIGHT=35&TIME=';
const lz=document.createElement('canvas');lz.width=24;lz.height=35;const lx=lz.getContext('2d',{willReadFrequently:true});
async function pide(u,seg=20){const a=new AbortController(),t=setTimeout(()=>a.abort(),seg*1e3);try{const r=await fetch(u,{signal:a.signal});if(!r.ok)throw Error(r.status);return r}finally{clearTimeout(t)}}
async function imagen(t){for(let k=0;k<3;k++)try{
  const b=await createImageBitmap(await(await pide(WM+iso(t))).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});lx.clearRect(0,0,24,35);lx.drawImage(b,0,0);const d=lx.getImageData(0,0,24,35).data;
  return CEL.map(c=>{const i=c*4;if(!d[i+3])return 0;const v=COL.get(d[i]<<16|d[i+1]<<8|d[i+2]);if(v!=null)return Math.round(v*50)/100;let m=1e9,w=0;for(const q of CMAP){const e=(q[0]-d[i])**2+(q[1]-d[i+1])**2+(q[2]-d[i+2])**2;if(e<m){m=e;w=q[3]}}return Math.round(w*50)/100})
  }catch(e){if(k===2)return null;await new Promise(r=>setTimeout(r,600*(k+1)))}}
let satCorre=null;
function leeSat(m,prog){return satCorre=(satCorre||Promise.resolve()).then(()=>_sat(m,prog)).catch(e=>{satE='No se pudo leer el satélite'})}
async function _sat(m,prog){
  satE='';let ok=null;
  if(REP)satH=m.n-6*H;else{
    let x;try{x=await(await pide(GI+`wmts/epsg4326/best/1.0.0/IMERG_Precipitation_Rate_30min/default/2km/all/${iso(m.ini-24*H).slice(0,10)}--${iso(m.n+24*H).slice(0,10)}.xml`)).text()}catch(e){const u=Math.max(0,...Object.keys(SAT).map(Number).filter(t=>t<=m.n));if(u>m.n-30*H){satH=u;return}throw e}
    const iv=[...x.matchAll(/(\d{4}-\d\d-\d\d(?:T[\d:]+Z)?)\/(\d{4}-\d\d-\d\d(?:T[\d:]+Z)?)\/PT30M/g)].map(a=>a.slice(1,3).map(s=>Date.parse(s.length<11?s+'T00:00:00Z':s)));
    if(!iv.length)throw Error('sin fechas');satH=Math.min(m.n,Math.max(...iv.map(a=>a[1])));ok=t=>iv.some(a=>t>=a[0]&&t<=a[1])}
  const T=[];for(let t=Math.floor(m.ini/18e5)*18e5+18e5;t<=satH;t+=18e5)if(!SAT[t]&&(!ok||ok(t)))T.push(t);
  let i=0,h=0;satP=T.length;await Promise.all(Array.from({length:10},async()=>{while(i<T.length){const t=T[i++],v=await imagen(t);if(v)SAT[t]=v;h++;prog&&prog(h/T.length)}}));
  if(!REP)try{const d={};for(const t in SAT)if(+t>Date.now()-5*24*H)d[t]=SAT[t];localStorage.setItem('ado_sat',JSON.stringify({n:CEL.length,d}))}catch(e){}}

// ---- pronostico: Open-Meteo. Decide el mayor de los dos modelos europeos (los demas se muestran)
const MOD={ec:'ecmwf_ifs025',ai:'ecmwf_aifs025_single',gf:'gfs_seamless',ic:'icon_seamless',ge:'gem_seamless'},MN={ec:'Europeo',ai:'Europeo con IA',gf:'EE. UU.',ic:'Alemán',ge:'Canadiense'};
let PRO={},proE='',COP={};try{COP=JSON.parse(localStorage.getItem('ado_pro')||'{}')}catch(e){}
async function leePro(cs,m){
  const cl=REP?'r'+m.d0:'v'+m.d0,fal=[];for(const c of cs)can(c).z.forEach((z,i)=>{const p=PRO[cl+c+i];if(!p||(!REP&&Date.now()-p.h>H))fal.push([c,i,z])});if(!fal.length)return;
  proE='';const s=REP?'_previous_day1':'',u=`https://${REP?'previous-runs-api':'api'}.open-meteo.com/v1/forecast?latitude=${fal.map(a=>a[2][2])}&longitude=${fal.map(a=>a[2][3])}&hourly=precipitation${s}&models=${Object.values(MOD)}&timezone=America%2FGuayaquil&`+(REP?`start_date=${ymd(m.d0-24*H)}&end_date=${ymd(m.d0+36*H)}`:'past_days=2&forecast_days=3');
  try{let j;for(let v=0;;v++)try{j=await(await pide(u,v?20:30)).json();break}catch(e){if(v||navigator.onLine===false)throw e;await new Promise(r=>setTimeout(r,1500))}if(!Array.isArray(j))j=[j];
    j.forEach((q,k)=>{const h=q.hourly,o={h:Date.now(),t0:Date.parse(h.time[0]+'Z')-EC,m:{}};for(const a in MOD){const v=h[`precipitation${s}_${MOD[a]}`];if(v&&v.some(x=>x!=null))o.m[a]=v}PRO[cl+fal[k][0]+fal[k][1]]=o;if(!REP)COP[fal[k][0]+fal[k][1]]=o});if(!REP)try{localStorage.setItem('ado_pro',JSON.stringify(COP))}catch(e){}
  }catch(e){proE='No se pudo leer el pronóstico';if(!REP)for(const[c,i]of fal){const o=COP[c+i];if(o&&!PRO[cl+c+i]&&Date.now()-o.h<24*H)PRO[cl+c+i]=o}}}
function sumaP(p,a,t0,t1){const v=p&&p.m[a];if(!v)return null;let s=0,n=0;for(let i=0;i<v.length;i++){const t=p.t0+i*H;if(t>t0&&t<=t1&&v[i]!=null){s+=v[i];n++}}return n?s:null}

// ---- la regla
const REGLA={suelo:30,noche:15,mucho:150},PLUV={suelo:20,mucho:100};
// advertencias del INAMHI ya publicadas (se marcan solas mientras rigen)
const AVI=[{a:Date.parse('2026-12-28T21:00:00Z'),b:Date.parse('2027-01-01T21:00:00Z'),t:'Advertencia 95 del INAMHI, del 28 de diciembre al 1 de enero',u:'https://eldiario.ec/ecuador/manabi-y-otras-provincias-estaran-bajo-alerta-por-lluvias-durante-el-feriado-de-ano-nuevo-27122026'}],rige=m=>REP?null:AVI.find(x=>x.a<m.n1&&x.b>m.n0);
const hoyK=m=>ymd(m.d0),marca=(c,k,m)=>{if(REP)return false;const g=E.marc[c];if(g&&g.d===hoyK(m)&&g[k]!=null)return!!g[k];return k==='aviso'&&!!rige(m)},manual=(c,m)=>!REP&&E.man[c]&&E.man[c].d===hoyK(m)?E.man[c]:{};
function calc(c,i,m=momentos()){
  const z=can(c).z[i],k=CI.get(z[0]*24+z[1]),p=PRO[(REP?'r':'v')+m.d0+c+i],o={c,i,z,nom:z[5]};let s=0,nt=0,nf_=0;
  if(satH!=null&&!satE)for(let t=Math.floor(m.ini/18e5)*18e5+18e5;t<=satH;t+=18e5){const v=SAT[t];if(v){s+=v[k];nt++}else nf_++}
  o.caido=nt?s:null;o.sin=nf_;const eu=(a,b)=>{const x=sumaP(p,'ec',a,b),y=sumaP(p,'ai',a,b);return x==null?y:y==null?x:Math.max(x,y)};
  o.fin=Math.max(m.t16,m.n);o.gap=nt?eu(satH,o.fin):null;o.m={};for(const a in MOD)o.m[a]=sumaP(p,a,m.n0,m.n1);o.noche=eu(m.n0,m.n1);o.gana=(o.m.ai??-1)>(o.m.ec??-1)?'ai':'ec';o.p=p;
  const h=manual(c,m);o.pl=h.p72!=null;o.p72=o.pl?h.p72:o.caido==null?null:o.caido+(o.gap||0);if(h.noche!=null){o.noche=h.noche;o.nm=1}
  o.av=marca(c,'aviso',m);o.or=marca(c,'orden',m);const U=o.pl?PLUV:REGLA;o.U=U;const n=o.noche;
  o.sd=o.p72==null||n==null;o.sa=0;
  if(o.sd)o.est=o.or||(o.p72!=null&&o.p72>=U.mucho)?'salir':o.av?'preparar':'falta';
  else{const suelo=o.p72>=U.suelo,llu=n>=REGLA.noche;o.est=o.or||(suelo&&llu)||o.p72>=U.mucho?'salir':llu||(suelo&&n>=8)||o.p72>=U.mucho/1.5?'preparar':'vigilar';if(o.av&&o.est==='vigilar'){o.est='preparar';o.sa=1}}
  o.pt=ORD[o.est]*1e3+(o.p72||0)/U.suelo+(n||0)/REGLA.noche;return o}
const calcC=(c,m)=>can(c).z.map((_,i)=>calc(c,i,m)).sort((a,b)=>b.pt-a.pt);
