'use strict';
// telefonos de antes de 2022
if(![].at)Object.defineProperty(Array.prototype,'at',{value(i){return this[i<0?this.length+i:i]}});
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
// si algo del programa falla, se dice
function falla(t){const f=$('#fallo');f.hidden=false;f.innerHTML=`<b>Algo falló en el visor.</b> ${esc(t||'Lo que ve puede estar incompleto.')} Vuelva a cargar la página.`}
addEventListener('error',e=>{if(e.filename&&e.filename.split('#')[0]===location.href.split('#')[0])falla()});addEventListener('unhandledrejection',e=>{if(!/extension:\/\//.test(String(e.reason&&e.reason.stack)))falla()});
const nf=(v,d=0)=>v==null||!isFinite(v)?'—':Number(v).toLocaleString('es-EC',{minimumFractionDigits:d,maximumFractionDigits:d});
const ap=v=>{const p=v>=1e5?1e3:v>=1e4?100:v>=100?10:1;return Math.round(v/p)*p},pl=(n,u,v)=>nf(n)+' '+(Math.round(n)===1?u:v),km=v=>nf(v,v<10?1:0);
// 1 o 2 personas no se dicen con numero exacto: podria saberse de quien se habla
const poc=(n,u='',v='')=>(n<0?'no se muestra':n>0&&n<3?`1 o 2 ${v}`:pl(n,u,v)).trim();
// el numero y su unidad no se separan de renglon
const UNI=/(\d) (m|mm|km|km²|%|°)(?=$|[^\wáéíóú²])/g,pega=e=>{const w=document.createTreeWalker(e,4);for(let n;n=w.nextNode();){const t=n.data,u=t.replace(UNI,'$1\u00a0$2');if(u!==t)n.data=u}};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const H=36e5,EC=-5*H,DIAS=['domingo','lunes','martes','miércoles','jueves','viernes','sábado'],MES=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'],dos=n=>String(n).padStart(2,'0'),L=ms=>new Date(ms+EC);
const diaT=(s,a)=>{const[y,m,d]=s.slice(0,10).split('-').map(Number);return`${d} de ${MES[m-1]}${a?` de ${y}`:''}`},diaC=s=>{const[,m,d]=s.split('-').map(Number);return`${d} ${MES[m-1].slice(0,3)}`},semana=s=>DIAS[new Date(s.slice(0,10)+'T12:00:00Z').getUTCDay()];
const horaL=h=>{const[a,b]=h.split(':').map(Number);return dos((a+19)%24)+':'+dos(b)};      // de hora universal a hora de Ecuador
// el tablero que esta junto a este visor; si se abre como archivo, el publico
const VER=$('meta[name=version]').content,HUE=$('meta[name=datos]').content,CASA=/^https?:$/.test(location.protocol)&&/\/visor\/(index\.html)?$/.test(location.pathname)?new URL('../',location.href).href:'https://pedrolozano120.github.io/antes-de-oscurecer/',EMB=$('#datos')?JSON.parse($('#datos').textContent):null;

// ---- datos: un archivo comprimido por canton. En la copia de un solo archivo van adentro de la pagina
const desc=async b=>{if(b[0]!==31||b[1]!==139)return b;return typeof DecompressionStream==='undefined'?abreGz(b):new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())};
// el mismo gzip, a mano: iPhone con iOS 15 y 16.0 a 16.3 no traen DecompressionStream
function abreGz(b){let p=10,w=0,q=0,n=0;const o=new Uint8Array(new DataView(b.buffer).getUint32(b.length-4,true)),bit=k=>{while(q<k){w|=b[p++]<<q;q+=8}const v=w&(1<<k)-1;w>>>=k;q-=k;return v};
  const arbol=L=>{const c=new Uint16Array(16),d=new Uint16Array(16),s=[];for(const l of L)c[l]++;c[0]=0;for(let i=1;i<16;i++)d[i]=d[i-1]+c[i-1];L.forEach((l,i)=>{if(l)s[d[l]++]=i});return{c,s}},sim=h=>{let a=0,f=0,i=0;for(let l=1;l<16;l++){a|=bit(1);const c=h.c[l];if(a-c<f)return h.s[i+a-f];i+=c;f=f+c<<1;a<<=1}throw Error('gzip')};
  const lb=[],le=[],db=[],de=[];for(let i=0,v=3;i<28;i++){le[i]=i<8?0:(i>>2)-1;lb[i]=v;v+=1<<le[i]}lb[28]=258;le[28]=0;for(let i=0,v=1;i<30;i++){de[i]=i<4?0:(i>>1)-1;db[i]=v;v+=1<<de[i]}
  for(let fin=0;!fin;){fin=bit(1);const t=bit(2);if(!t){q=w=0;const l=b[p]|b[p+1]<<8;p+=4;o.set(b.subarray(p,p+l),n);p+=l;n+=l;continue}let A,B;
    if(t===1){A=arbol(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));B=arbol(Array(30).fill(5))}else{const x=bit(5)+257,y=bit(5)+1,z=bit(4)+4,k=Array(19).fill(0),L=[];for(let i=0;i<z;i++)k[[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15][i]]=bit(3);const h=arbol(k);while(L.length<x+y){const s=sim(h);if(s<16)L.push(s);else{const v=s===16?L.at(-1):0;let r=s===16?3+bit(2):s===17?3+bit(3):11+bit(7);while(r--)L.push(v)}}A=arbol(L.slice(0,x));B=arbol(L.slice(x))}
    for(let s;(s=sim(A))!==256;)if(s<256)o[n++]=s;else{let l=lb[s-257]+bit(le[s-257]);const d=sim(B),r=db[d]+bit(de[d]);while(l--){o[n]=o[n-r];n++}}}
  return o}
const b64=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
async function trae(n){if(EMB)return b64(EMB[n]);for(let k=0;;k++)try{const r=await fetch(`datos/${n}?v=${HUE}`);if(!r.ok)throw Error(r.status);return new Uint8Array(await r.arrayBuffer())}catch(e){if(k>1)throw e;await new Promise(r=>setTimeout(r,900*(k+1)))}}
function varis(b){const o=[];let v=0,m=1;for(let i=0;i<b.length;i++){v+=(b[i]&127)*m;if(b[i]&128)m*=128;else{o.push(v);v=0;m=1}}return o}
const sumas=a=>{for(let i=1;i<a.length;i++)a[i]+=a[i-1];return a};
let COM=null,LIM=null,CAN=[],DAT=null;const cacheD=new Map();
// con internet lento la pagina se ve antes que los datos: hasta que lleguen, tocar un mapa o un boton no hace nada
for(const t of['click','change','input','keydown','pointerdown','pointermove','pointerup'])addEventListener(t,e=>{if(!DAT&&e.target.closest&&e.target.closest('#agua,main'))e.stopPropagation()},true);
async function abreComun(){const j=JSON.parse(new TextDecoder().decode(await desc(await trae('comun.gz'))));COM=j;CAN=j.can;armaLim(j.lim)}
async function abrir(c){
  if(cacheD.has(c)){const d=cacheD.get(c);cacheD.delete(c);cacheD.set(c,d);return d}
  const b=await desc(await trae(c+'.gz')),n=new DataView(b.buffer,b.byteOffset).getUint32(0,true),D=JSON.parse(new TextDecoder().decode(b.subarray(4,4+n))),B=b.slice(4+n),sec=k=>D.bin[k]?B.subarray(D.bin[k][0],D.bin[k][0]+D.bin[k][1]):null;
  // zona baja: cada punto de 30 m con su clase oficial, su altura sobre el rio y su parroquia
  const N=D.nz,w=D.g[2],col=new Uint16Array(N),row=new Uint16Array(N),R=varis(sec('zr'));let i=0,p=0;for(let j=0;j<R.length;j+=2){p+=R[j];for(let k=R[j+1];k--;p++,i++){col[i]=p%w;row[i]=p/w|0}}
  const sv=sec('ve');D.Z={n:N,col,row,cl:sec('cl'),h:sec('h'),pa:sec('pa'),an:sec('an'),ve:Uint8Array.from({length:N},(_,i)=>sv[i>>3]>>(7-(i&7))&1)};
  const ag=sec('ag'),ym=sec('ym');let o=0;D.MF=D.al.map(l=>[ag,o,o+=l]);o=0;D.Y=D.Y.map(([y,d,l])=>({y,d,m:[ym,o,o+=l]}));
  if(D.so){const f=sumas(varis(sec('so')));D.so.col=Uint16Array.from(f,x=>x%w);D.so.row=Uint16Array.from(f,x=>x/w|0)}
  Object.assign(D,D.b);D.ox=-D.x0;D.oy=1e7-D.y0;D.PQ=LIM.de.get(c).P;D.pq=LIM.M[c][0];D.lab=D.lab.filter(l=>!/^(parroquia|cant[oó]n|provincia|predio) |^casa familia|^(manzana( \w)?|casa|urbanizaci[oó]n)$/i.test(l[0]));for(const l of D.lab)l[0]=l[0][0].toUpperCase()+l[0].slice(1);
  // los nombres largos venian cortados a 58 letras: se quita la palabra a medias
  D.ref=D.ref.filter(r=>!/^casa familia|^predio |^(manzana( \w)?|casa|urbanizaci[oó]n)$/i.test(r[0])||(r[0]='',true));for(const r of D.ref)if(r[0].length>57)r[0]=r[0].replace(/\s+\S*$/,'')+'…';
  const ab=(v,o)=>{const a=new Int32Array(v.length-o);let x=0,y=0;for(let i=o;i<v.length;i+=2){x+=v[i];y+=v[i+1];a[i-o]=x;a[i-o+1]=y}return a},cj=a=>{let q=[1e9,1e9,-1e9,-1e9];for(let j=0;j<a.length;j+=2){q[0]=Math.min(q[0],a[j]);q[1]=Math.min(q[1],a[j+1]);q[2]=Math.max(q[2],a[j]);q[3]=Math.max(q[3],a[j+1])}return q};
  D.P=D.pol.map(v=>v?ab(v,0):null);D.B=D.P.map(a=>a?cj(a):null);D.LN=D.ln.map(v=>({k:v[0],a:ab(v,1)}));D.VI=D.vi.map(v=>{const a=ab(v,2);return{k:v[0],r:v[1],a,b:cj(a)}});delete D.pol;delete D.ln;delete D.vi;delete D.b;
  secar(D);cacheD.set(c,D);if(cacheD.size>4)cacheD.delete(cacheD.keys().next().value);return D}
const masc=(D,m)=>sumas(varis(m[0].subarray(m[1],m[2])));                                     // puntos con agua de una fecha
function aGeo(D,x,y){const a=6378137,f=1/298.257223563,k0=.9996,e2=f*(2-f),r=Math.sqrt(1-e2),e1=(1-r)/(1+r),ep=e2/(1-e2);x+=D.x0-5e5;y+=D.y0-1e7;
  const mu=y/k0/(a*(1-e2/4-3*e2*e2/64-5*e2**3/256)),p=mu+(1.5*e1-27*e1**3/32)*Math.sin(2*mu)+(21*e1*e1/16-55*e1**4/32)*Math.sin(4*mu)+151*e1**3/96*Math.sin(6*mu),s=Math.sin(p),C=ep*Math.cos(p)**2,T=Math.tan(p)**2,N=a/Math.sqrt(1-e2*s*s),R=a*(1-e2)/(1-e2*s*s)**1.5,q=x/(N*k0);
  return[(p-N*Math.tan(p)/R*(q*q/2-(5+3*T+10*C-4*C*C-9*ep)*q**4/24))*180/Math.PI,-81+(q-(1+2*T+C)*q**3/6)/Math.cos(p)*180/Math.PI]}
const gmap=(D,x,y)=>{const[la,lo]=aGeo(D,x,y);return`https://www.google.com/maps/search/?api=1&query=${la.toFixed(5)},${lo.toFixed(5)}`};
async function pide(u,seg=25){const a=new AbortController(),t=setTimeout(()=>a.abort(),seg*1e3);try{const r=await fetch(u,{signal:a.signal,credentials:'omit',referrerPolicy:'no-referrer'});if(!r.ok)throw Error(r.status);return r}finally{clearTimeout(t)}}
const baja=(n,t,tipo='text/csv;charset=utf-8')=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([tipo.startsWith('text/csv')?'\ufeff'+t:t],{type:tipo}));a.download=n;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4e3)};
const csv=F=>F.map(f=>f.map(v=>{v=v==null?'':typeof v==='number'?String(v).replace('.',','):String(v);if(/^[=+@-]/.test(v)&&!/^-?[\d,]+$/.test(v))v="'"+v;return/[;"\n]/.test(v)?`"${v.replace(/"/g,'""')}"`:v}).join(';')).join('\r\n');
