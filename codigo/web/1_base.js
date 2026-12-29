'use strict';
if(![].at)Object.defineProperty(Array.prototype,'at',{value(i){return this[i<0?this.length+i:i]}});
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const lee=id=>JSON.parse($('#'+id).textContent),PAQ=lee('paq'),CAN=lee('can'),CMAP=lee('cmap'),PRU=lee('pru');
const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
// si algo del programa falla, se dice: una decision vieja en la pantalla es peor que ninguna
function falla(t){const f=$('#fallo');if(!f)return;f.hidden=false;f.innerHTML=`<b>Algo falló en el tablero.</b> ${esc(t||'Lo que ve puede estar viejo.')} Vuelva a cargar la página. Si sigue igual, decida con la lluvia medida a mano. <button class="btn peq" id="b-recarga">Volver a cargar</button>`}
addEventListener('error',e=>{if(e.filename&&e.filename.split('#')[0]===location.href.split('#')[0])falla()});addEventListener('unhandledrejection',e=>{if(!/extension:\/\//.test(String(e.reason&&e.reason.stack)))falla()});
const nf=(v,d=0)=>v==null||!isFinite(v)?'—':Number(v).toLocaleString('es-EC',{minimumFractionDigits:d,maximumFractionDigits:d});
// 29,6 no se escribe «30» si el limite es 30: se leeria como que ya llego
const nl=(v,l)=>v!=null&&v<l&&Math.round(v)>=l?nf(Math.floor(v*10)/10,1):nf(v);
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
// todo lo que entra (lo guardado, otra pestaña, una copia, la respuesta de un servicio) pasa por aqui: solo queda lo que tiene la forma esperada
const can=c=>CAN.find(a=>a.c===c),num=(v,a,b)=>typeof v==='number'&&isFinite(v)&&v>=a&&v<=b?v:null,obj=x=>x&&typeof x==='object'&&!Array.isArray(x)?x:{},lista=(x,n)=>Array.isArray(x)?x.slice(0,n):[],DIA=/^20\d\d-[01]\d-[0-3]\d$/;
const texto=(s,n=160)=>typeof s==='string'?s.replace(/[\u0000-\u001f\u007f\u200b-\u200f\u2028-\u202e\u2060-\u2069\ufeff]/g,' ').trim().slice(0,n):'';
const sectorL=s=>{s=obj(s);const n=texto(s.n,60);return n&&{n,t:texto(s.t),mv:s.mv?1:0,of:s.of?1:0,fo:DIA.test(s.fo)?s.fo:'',q:texto(s.q),s:typeof s.s==='string'&&/^https:\/\/[\w.-]+\//.test(s.s)?s.s.slice(0,400):'',ap:s.ap?1:0,ids:[...new Set(lista(s.ids,2e4).filter(k=>typeof k==='string'&&/^\d{15}$/.test(k)))]}};
const albL=a=>{a=obj(a);const n=texto(a.n,80);return n&&{n,q:texto(a.q),l:num(a.l,0,99999)}},lectL=x=>{x=obj(x);const t=num(x.t,17e11,4e12),n=num(x.n,0,500);return t!=null&&n!=null&&{t,n,v:x.v?1:0}};
function limpia(j){j=obj(j);const S={canton:can(j.canton)?j.canton:'0801',prov:/^(Esmeraldas|Manabí)$/.test(j.prov)?j.prov:'',sect:{},alb:{},marc:{},man:{},bot:{},reg:{},dec:{}},de=k=>obj(j[k]);
  for(const{c,z}of CAN){let v=de('sect')[c];if(Array.isArray(v))S.sect[c]=lista(v,300).map(sectorL).filter(Boolean);v=de('alb')[c];if(Array.isArray(v))S.alb[c]=lista(v,200).map(albL).filter(Boolean);
    v=obj(de('marc')[c]);if(DIA.test(v.d)){S.marc[c]={d:v.d};for(const k of['orden','aviso'])if(typeof v[k]==='boolean')S.marc[c][k]=v[k]}
    v=obj(de('man')[c]);if(DIA.test(v.d))S.man[c]={d:v.d,p72:num(v.p72,0,2000),noche:num(v.noche,0,1000)};
    v=obj(de('reg')[c]);if(DIA.test(v.d))S.reg[c]={d:v.d,v:[0,1,2,3,4].map(i=>lista(v.v,5)[i]===true)};
    v=obj(de('dec')[c]);if(DIA.test(v.d)){const q={};z.forEach((_,i)=>{const x=obj(obj(v.z)[i]),t=num(x.t,17e11,4e12);if(t!=null)q[i]={t,p:num(x.p,0,5000),n:num(x.n,0,5000)}});S.dec[c]={d:v.d,z:q}}
    v=obj(de('bot')[c]);const b=Object.create(null);for(const n of Object.keys(v).slice(0,300)){const L=lista(v[n],2000).map(lectL).filter(Boolean);if(L.length)b[texto(n,60)||'Otro lugar']=L.sort((a,b)=>a.t-b.t)}S.bot[c]=b}
  return S}
const CL='antes_de_oscurecer_v1',lectura=s=>{try{return JSON.parse(s||'{}')}catch(e){return null}};let E,crudo=null;try{crudo=localStorage.getItem(CL)}catch(e){}
E=limpia(lectura(crudo));if(lectura(crudo)===null)try{localStorage.setItem(CL+'_danado',crudo)}catch(e){}
// se guarda al instante: una lectura de madrugada no se pierde porque alguien cerro la pagina. Si no hay espacio, se sacrifica la lluvia guardada
let mudo=0;const guarda=()=>{if(mudo)return;const j=JSON.stringify(E);let ok=1;try{localStorage.setItem(CL,j)}catch(e){try{localStorage.removeItem('ado_sat');localStorage.removeItem('ado_pro');localStorage.setItem(CL,j)}catch(x){ok=0}}$('#nosave').hidden=!!ok};

// ---- datos del canton
let DAT=null;const cacheD={},infla=async s=>{const b=Uint8Array.from(atob(s),x=>x.charCodeAt(0));return JSON.parse(typeof DecompressionStream==='undefined'?new TextDecoder().decode(abreGz(b)):await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text())};
// el mismo gzip, a mano: iPhone con iOS 15 y 16.0 a 16.3 no traen DecompressionStream
function abreGz(b){let p=10,w=0,q=0,n=0;const o=new Uint8Array(new DataView(b.buffer).getUint32(b.length-4,true)),bit=k=>{while(q<k){w|=b[p++]<<q;q+=8}const v=w&(1<<k)-1;w>>>=k;q-=k;return v};
  const arbol=L=>{const c=new Uint16Array(16),d=new Uint16Array(16),s=[];for(const l of L)c[l]++;c[0]=0;for(let i=1;i<16;i++)d[i]=d[i-1]+c[i-1];L.forEach((l,i)=>{if(l)s[d[l]++]=i});return{c,s}},sim=h=>{let a=0,f=0,i=0;for(let l=1;l<16;l++){a|=bit(1);const c=h.c[l];if(a-c<f)return h.s[i+a-f];i+=c;f=f+c<<1;a<<=1}throw Error('gzip')};
  const lb=[],le=[],db=[],de=[];for(let i=0,v=3;i<28;i++){le[i]=i<8?0:(i>>2)-1;lb[i]=v;v+=1<<le[i]}lb[28]=258;le[28]=0;for(let i=0,v=1;i<30;i++){de[i]=i<4?0:(i>>1)-1;db[i]=v;v+=1<<de[i]}
  for(let fin=0;!fin;){fin=bit(1);const t=bit(2);if(!t){q=w=0;const l=b[p]|b[p+1]<<8;p+=4;o.set(b.subarray(p,p+l),n);p+=l;n+=l;continue}let A,B;
    if(t===1){A=arbol(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));B=arbol(Array(30).fill(5))}else{const x=bit(5)+257,y=bit(5)+1,z=bit(4)+4,k=Array(19).fill(0),L=[];for(let i=0;i<z;i++)k[[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15][i]]=bit(3);const h=arbol(k);while(L.length<x+y){const s=sim(h);if(s<16)L.push(s);else{const v=s===16?L.at(-1):0;let r=s===16?3+bit(2):s===17?3+bit(3):11+bit(7);while(r--)L.push(v)}}A=arbol(L.slice(0,x));B=arbol(L.slice(x))}
    for(let s;(s=sim(A))!==256;)if(s<256)o[n++]=s;else{let l=lb[s-257]+bit(le[s-257]);const d=sim(B),r=db[d]+bit(de[d]);while(l--){o[n]=o[n-r];n++}}}
  return o}
async function abrir(c){
  if(cacheD[c])return cacheD[c];
  const[D,G]=await Promise.all([infla(PAQ[c]),abreLim()]);D.ox=-D.x0;D.oy=1e7-D.y0;D.PQ=G.de.get(c).P;D.pa=G.M[c][0];D.fu=new Map(G.M[c][1]);D.lab=D.lab.filter(l=>!/^(parroquia|cant[oó]n|provincia|predio) |^casa familia|^(manzana( \w)?|casa|urbanizaci[oó]n)$/i.test(l[0]));for(const r of D.ref)if(/^casa familia|^predio |^(manzana( \w)?|casa|urbanizaci[oó]n)$/i.test(r[0]))r[0]='';
  const ab=(v,o)=>{const a=new Int32Array(v.length-o);let x=0,y=0;for(let i=o;i<v.length;i+=2){x+=v[i];y+=v[i+1];a[i-o]=x;a[i-o+1]=y}return a};
  D.P=D.pol.map(v=>v?ab(v,0):null);D.B=D.P.map((a,i)=>{if(!a)return null;let q=[1e9,1e9,-1e9,-1e9];for(let j=0;j<a.length;j+=2){q[0]=Math.min(q[0],a[j]);q[1]=Math.min(q[1],a[j+1]);q[2]=Math.max(q[2],a[j]);q[3]=Math.max(q[3],a[j+1])}return q});
  D.LN=D.ln.map(v=>({k:v[0],a:ab(v,1)}));D.ix=new Map(D.id.map((k,i)=>[k,i]));delete D.pol;delete D.ln;secar(D);return cacheD[c]=D}
function aGeo(x,y){const a=6378137,f=1/298.257223563,k0=.9996,e2=f*(2-f),r=Math.sqrt(1-e2),e1=(1-r)/(1+r),ep=e2/(1-e2);x+=DAT.x0-5e5;y+=DAT.y0-1e7;
  const mu=y/k0/(a*(1-e2/4-3*e2*e2/64-5*e2**3/256)),p=mu+(1.5*e1-27*e1**3/32)*Math.sin(2*mu)+(21*e1*e1/16-55*e1**4/32)*Math.sin(4*mu)+151*e1**3/96*Math.sin(6*mu),s=Math.sin(p),C=ep*Math.cos(p)**2,T=Math.tan(p)**2,N=a/Math.sqrt(1-e2*s*s),R=a*(1-e2)/(1-e2*s*s)**1.5,D=x/(N*k0);
  return[(p-N*Math.tan(p)/R*(D*D/2-(5+3*T+10*C-4*C*C-9*ep)*D**4/24))*180/Math.PI,-81+(D-(1+2*T+C)*D**3/6)/Math.cos(p)*180/Math.PI]}
const gmap=(x,y)=>{const[la,lo]=aGeo(x,y);return`https://www.google.com/maps/search/?api=1&query=${la.toFixed(5)},${lo.toFixed(5)}`};
function sol(lat,lon,ms){const R=Math.PI/180,d=L(ms),N=(Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-Date.UTC(d.getUTCFullYear(),0,1))/864e5,g=2*Math.PI/365*(N+.5),c=Math.cos,s=Math.sin,eq=229.18*(.000075+.001868*c(g)-.032077*s(g)-.014615*c(2*g)-.040849*s(2*g)),de=.006918-.399912*c(g)+.070257*s(g)-.006758*c(2*g)+.000907*s(2*g)-.002697*c(3*g)+.00148*s(3*g),ha=Math.acos(c(90.833*R)/(c(lat*R)*c(de))-Math.tan(lat*R)*Math.tan(de))/R,m=420-4*lon-eq;const d0=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-EC;return[d0+(m-4*ha)*6e4,d0+(m+4*ha)*6e4]}

// ---- momentos: la decision es a las 16:00; la noche va de 18:00 a 08:00. Hasta las 08:00 sigue valiendo la decision de la tarde anterior
let REP=null;
function momentos(){const n=REP?REP.t:Date.now(),d=L(n-8*H),d0=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())-EC,t16=d0+16*H;return{n,d0,t16,ini:(n<t16?t16:n)-72*H,n0:d0+18*H,n1:d0+32*H}}

// ---- lluvia que ya cayo: IMERG de la NASA, imagen de 24x35 celdas cada media hora
const CEL=[...new Set(CAN.flatMap(a=>a.z.map(z=>z[0]*24+z[1])))],CI=new Map(CEL.map((c,i)=>[c,i])),COL=new Map(CMAP.map(a=>[a[0]<<16|a[1]<<8|a[2],a[3]]));
// VAC: imagenes sin un solo punto de lluvia. relS y relP: el satelite o el pronostico dicen que el reloj del equipo esta mal
let SAT={},VAC=new Set(),satH=null,satE='',satP=0,relS=0,relP=0;
try{const s=obj(lectura(localStorage.getItem('ado_sat')));if(s.n===CEL.length)for(const t in obj(s.d)){const v=s.d[t];if(num(+t,Date.now()-12*24*H,Date.now()+H)!=null&&Array.isArray(v)&&v.length===CEL.length&&v.every(x=>num(x,0,60)!=null))SAT[t]=v}for(const t of lista(s.b,2e3))if(SAT[t])VAC.add(+t)}catch(e){}
const GI='https://gibs.earthdata.nasa.gov/',WM=GI+'wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=IMERG_Precipitation_Rate_30min&STYLES=&FORMAT=image/png&TRANSPARENT=TRUE&SRS=EPSG:4326&BBOX=-81.2,-2,-78.8,1.5&WIDTH=24&HEIGHT=35&TIME=';
const lz=document.createElement('canvas');lz.width=24;lz.height=35;const lx=lz.getContext('2d',{willReadFrequently:true});
async function pide(u,seg=20,o={}){const a=new AbortController(),t=setTimeout(()=>a.abort(),seg*1e3);try{const r=await fetch(u,{signal:a.signal,credentials:'omit',referrerPolicy:'no-referrer',...o});if(!r.ok)throw Error(r.status);return r}finally{clearTimeout(t)}}
// cada color es una cantidad de lluvia. Si el color no esta en la tabla de la NASA, la imagen no es la esperada y se cuenta como lectura perdida
async function imagen(t){for(let k=0;k<2;k++)try{
  const b=await createImageBitmap(await(await pide(WM+iso(t),12)).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(b.width!==24||b.height!==35)throw Error('imagen');lx.clearRect(0,0,24,35);lx.drawImage(b,0,0);const d=lx.getImageData(0,0,24,35).data;
  const v=CEL.map(c=>{const i=c*4;if(!d[i+3])return 0;const v=COL.get(d[i]<<16|d[i+1]<<8|d[i+2]);if(v!=null)return Math.round(v*50)/100;let m=1e9,w=0;for(const q of CMAP){const e=(q[0]-d[i])**2+(q[1]-d[i+1])**2+(q[2]-d[i+2])**2;if(e<m){m=e;w=q[3]}}if(m>90)throw Error('color');return Math.round(w*50)/100});
  let n=3;while(n<d.length&&!d[n])n+=4;n<d.length?VAC.delete(t):VAC.add(t);return v
  }catch(e){if(k||e.name==='AbortError')return null;await new Promise(r=>setTimeout(r,700))}}
let satCorre=null;const VLE=new Map();
function leeSat(m,prog){return satCorre=(satCorre||Promise.resolve()).then(()=>_sat(m,prog)).catch(e=>{satE='No se pudo leer el satélite'})}
async function _sat(m,prog){
  satE='';let ok=null;
  if(REP)satH=m.n-6*H;else{
    let x;try{x=await(await pide(GI+`wmts/epsg4326/best/1.0.0/IMERG_Precipitation_Rate_30min/default/2km/all/${iso(m.ini-24*H).slice(0,10)}--${iso(m.n+24*H).slice(0,10)}.xml`)).text()}catch(e){const u=Math.max(0,...Object.keys(SAT).map(Number).filter(t=>t<=m.n));if(u>m.n-30*H){satH=u;return}throw e}
    const iv=[...x.matchAll(/(\d{4}-\d\d-\d\d(?:T[\d:]+Z)?)\/(\d{4}-\d\d-\d\d(?:T[\d:]+Z)?)\/PT30M/g)].map(a=>a.slice(1,3).map(s=>Date.parse(s.length<11?s+'T00:00:00Z':s)));
    if(!iv.length)throw Error('sin fechas');const u=Math.max(...iv.map(a=>a[1]));relS=u>m.n+2*H?1:0;satH=Math.min(m.n,u);ok=t=>iv.some(a=>t>=a[0]&&t<=a[1])}
  const T=[];for(let t=Math.floor(m.ini/18e5)*18e5+18e5;t<=satH;t+=18e5)if((!SAT[t]||(!REP&&VAC.has(t)&&Date.now()-(VLE.get(t)||0)>H))&&(!ok||ok(t)))T.push(t);
  // si el servicio no contesta, no se espera sin fin: a las 12 fallas seguidas o al minuto y cuarto se sigue con lo que haya
  let i=0,h=0,mal=0;const tope=Date.now()+75e3;satP=T.length;await Promise.all(Array.from({length:10},async()=>{while(i<T.length&&mal<12&&Date.now()<tope){const t=T[i++],v=await imagen(t);if(v){SAT[t]=v;VLE.set(t,Date.now());mal=0}else mal++;h++;prog&&prog(h/T.length)}}));
  if(!REP)try{const d={};for(const t in SAT)if(+t>Date.now()-5*24*H)d[t]=SAT[t];localStorage.setItem('ado_sat',JSON.stringify({n:CEL.length,d,b:[...VAC].filter(t=>d[t])}))}catch(e){}}

// ---- pronostico: Open-Meteo. Decide el mayor de los dos modelos europeos (los demas se muestran)
const MOD={ec:'ecmwf_ifs025',ai:'ecmwf_aifs025_single',gf:'gfs_seamless',ic:'icon_seamless',ge:'gem_seamless'},MN={ec:'Europeo',ai:'Europeo con IA',gf:'EE. UU.',ic:'Alemán',ge:'Canadiense'};
const PD=4,pronL=o=>{o=obj(o);const h=num(o.h,17e11,4e12),t0=num(o.t0,17e11,4e12),m={};if(h==null||t0==null)return null;for(const a in MOD){const v=lista(obj(o.m)[a],400).map(x=>num(x,-1,200)==null?null:Math.max(0,x));if(v.some(x=>x!=null))m[a]=v}return Object.keys(m).length?{h,t0,m}:null};
let PRO={},proE='',COP={};try{const g=obj(lectura(localStorage.getItem('ado_pro')));for(const{c,z}of CAN)z.forEach((_,i)=>{const o=pronL(g[c+i]);if(o)COP[c+i]=o})}catch(e){}
async function leePro(cs,m){
  const cl=REP?'r'+m.d0:'v'+m.d0,fal=[];for(const c of cs)can(c).z.forEach((z,i)=>{const p=PRO[cl+c+i];if(!p||(!REP&&Date.now()-p.h>H))fal.push([c,i,z])});if(!fal.length)return;
  proE='';const s=REP?'_previous_day1':'',u=`https://${REP?'previous-runs-api':'api'}.open-meteo.com/v1/forecast?latitude=${fal.map(a=>a[2][2])}&longitude=${fal.map(a=>a[2][3])}&hourly=precipitation${s}&models=${Object.values(MOD)}&timezone=America%2FGuayaquil&`+(REP?`start_date=${ymd(m.d0-PD*24*H)}&end_date=${ymd(m.d0+36*H)}`:`past_days=${PD}&forecast_days=3`);
  try{let j;for(let v=0;;v++)try{j=await(await pide(u,v?20:30)).json();break}catch(e){if(v||navigator.onLine===false)throw e;await new Promise(r=>setTimeout(r,1500))}if(!Array.isArray(j))j=[j];if(j.length!==fal.length)throw Error('respuesta');let mal=0;
    j.forEach((q,k)=>{const h=obj(obj(q).hourly),t=lista(h.time,1)[0];if(typeof t!=='string'||!/^\d{4}-\d\d-\d\dT00:00$/.test(t))return mal++;const v={};for(const a in MOD)v[a]=h[`precipitation${s}_${MOD[a]}`];const o=pronL({h:Date.now(),t0:Date.parse(t+'Z')-EC,m:v});if(!o)return mal++;
      if(!REP){const x=L(Date.now()).getUTCHours();relP=t.slice(0,10)!==ymd(Date.now()-PD*24*H)&&x>0&&x<23?1:0;COP[fal[k][0]+fal[k][1]]=o}PRO[cl+fal[k][0]+fal[k][1]]=o});
    if(!REP)try{localStorage.setItem('ado_pro',JSON.stringify(COP))}catch(e){}if(mal)throw Error('respuesta')
  }catch(e){proE='No se pudo leer el pronóstico';if(!REP)for(const[c,i]of fal){const o=COP[c+i];if(o&&!PRO[cl+c+i]&&Date.now()-o.h<24*H)PRO[cl+c+i]=o}}}
// suma por horas; con menos de 9 de cada 10 horas no hay suma, porque se quedaria corta. llenaP hace lo mismo con medias horas sueltas
function sumaP(p,a,t0,t1){const v=p&&p.m[a];if(!v)return null;let s=0,n=0;for(let i=0;i<v.length;i++){const t=p.t0+i*H;if(t>t0&&t<=t1&&v[i]!=null){s+=v[i];n++}}return n&&n>=(t1-t0)/H*.9-1?s:null}
function llenaP(p,a,F){const v=p&&p.m[a];if(!v)return null;let s=0,n=0;for(const t of F){const x=v[Math.ceil((t-p.t0)/H)];if(x!=null){s+=x/2;n++}}return n&&n>=F.length*.9?s:null}

// ---- la regla
const REGLA={suelo:30,noche:15,mucho:150},PLUV={suelo:20,mucho:100};
// advertencias del INAMHI ya publicadas (se marcan solas mientras rigen)
const AVI=[{a:Date.parse('2026-12-28T21:00:00Z'),b:Date.parse('2027-01-01T21:00:00Z'),t:'Advertencia 95 del INAMHI, del 28 de diciembre al 1 de enero',u:'https://eldiario.ec/ecuador/manabi-y-otras-provincias-estaran-bajo-alerta-por-lluvias-durante-el-feriado-de-ano-nuevo-27122026'}],rige=m=>REP?null:AVI.find(x=>x.a<m.n1&&x.b>m.n0);
const hoyK=m=>ymd(m.d0),marca=(c,k,m)=>{if(REP)return false;const g=E.marc[c];if(g&&g.d===hoyK(m)&&g[k]!=null)return!!g[k];return k==='aviso'&&!!rige(m)},manual=(c,m)=>!REP&&E.man[c]&&E.man[c].d===hoyK(m)?E.man[c]:{};
const EU=['ec','ai'],OTR=['gf','ic','ge'],mayorM=(A,f)=>{let m=null;for(const a of A){const v=f(a);if(v!=null&&(m==null||v>m))m=v}return m};
function calc(c,i,m=momentos()){
  const z=can(c).z[i],k=CI.get(z[0]*24+z[1]),p=PRO[(REP?'r':'v')+m.d0+c+i],o={c,i,z,nom:z[5],p,fin:Math.max(m.t16,m.n)},hs=satH!=null&&!satE?satH:null,F=[],V=[];let s=0,nt=0;
  // manda el mayor de los dos modelos europeos; si no llego ninguno, el mayor de los otros tres
  const mod=f=>{const x=mayorM(EU,f);if(x!=null)return x;const y=mayorM(OTR,f);if(y!=null)o.otro=1;return y};
  if(hs!=null)for(let t=Math.floor(m.ini/18e5)*18e5+18e5;t<=hs;t+=18e5){const v=SAT[t];if(!v)F.push(t);else if(VAC.has(t))V.push(t);else{s+=v[k];nt++}}
  // una imagen toda en blanco es una hora seca, salvo que el modelo ponga ahi 5 mm o mas: en 700 casos reales nunca paso de 3,8
  if(V.length){if(mayorM(EU,a=>llenaP(p,a,V))>=5)F.push(...V);else nt+=V.length}
  // las horas que el satelite no trajo se llenan con el modelo; si no trajo ninguna, las 72 horas son del modelo
  o.fa=new Set(F);o.sin=F.length;o.rel=F.length?mod(a=>llenaP(p,a,F)):0;o.gap=null;o.corto=0;
  if(nt){o.caido=s+(o.rel||0);o.gap=mod(a=>sumaP(p,a,hs,o.fin));o.corto=(o.rel==null&&F.length>7)||(o.gap==null&&o.fin-hs>2*H)?1:0}else{o.mod=1;o.caido=mod(a=>sumaP(p,a,m.ini,o.fin))}
  o.m={};for(const a in MOD)o.m[a]=sumaP(p,a,m.n0,m.n1);o.noche=mod(a=>o.m[a]);o.uno=EU.filter(a=>o.m[a]!=null).length===1;o.gana=(EU.some(a=>o.m[a]!=null)?EU:OTR).reduce((a,b)=>(o.m[b]??-1)>(o.m[a]??-1)?b:a);
  const h=manual(c,m);o.pl=h.p72!=null;o.p72=o.pl?h.p72:o.caido==null?null:o.caido+(o.gap||0);if(h.noche!=null){o.noche=h.noche;o.nm=1}
  o.av=marca(c,'aviso',m);o.or=marca(c,'orden',m);const U=o.pl?PLUV:REGLA;o.U=U;const n=o.noche;
  o.sd=o.p72==null||n==null;o.sa=0;const suelo=o.p72!=null&&o.p72>=U.suelo,llu=n!=null&&n>=REGLA.noche;o.lim=(suelo&&llu)||(o.p72!=null&&o.p72>=U.mucho);
  if(o.sd)o.est=o.or||o.lim?'salir':o.av?'preparar':'falta';
  else{o.est=o.or||o.lim?'salir':llu||(suelo&&n>=8)||o.p72>=U.mucho/1.5?'preparar':'vigilar';if(o.av&&o.est==='vigilar'){o.est='preparar';o.sa=1}
    // con horas perdidas y nada con que llenarlas, la suma se queda corta: sirve para decir «Salir», no para decir «Vigilar»
    if(o.corto&&!o.pl&&o.est==='vigilar')o.est='falta'}
  // desde las 16:00, un «Salir» no se baja hasta las 08:00 aunque los datos nuevos marquen menos. Lo que usted escribe si manda
  const g=REP||o.pl||o.nm?null:E.dec[c]&&E.dec[c].d===hoyK(m)&&E.dec[c].z[i];if(g){o.dec=g;if(o.est!=='salir'){o.est='salir';o.fijo=g}}
  o.pt=ORD[o.est]*1e3+(o.p72||0)/U.suelo+(n||0)/REGLA.noche;return o}
const calcC=(c,m)=>can(c).z.map((_,i)=>calc(c,i,m)).sort((a,b)=>b.pt-a.pt);
function fija(c,R,m){if(REP||m.n<m.t16)return;const d=hoyK(m);let k=0;for(const q of R)if(q.lim&&!q.pl&&!q.nm){const g=E.dec[c]&&E.dec[c].d===d?E.dec[c]:E.dec[c]={d,z:{}};if(!g.z[q.i]){g.z[q.i]={t:m.n,p:q.p72,n:q.noche};k=1}}if(k)guarda()}
