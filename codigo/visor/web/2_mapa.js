// ================= Mapas: se dibujan aqui mismo, sin librerias ni internet. Puede haber varios a la vez y moverse juntos
// Coordenadas: metros UTM 17 Sur desde el origen del canton (el mapa de lluvia usa el origen de las provincias)
let COLS={};const NC=['n0','n1','n2','n3','rio','rio2','tinta','tinta2','papel','mapa','accion','linea','marca','mar','fuera','lim','lim-t','agua','w1','w2','w3','w4','w5','f4','f3','f2','f0','ero','t1','t2','t3','t4','t5','via','via-c','prep','ll1','ll2','ll3','ll4','ll5','ll6','ll7','ll8'];
const colores=()=>{COLS={osc:matchMedia('(prefers-color-scheme:dark)').matches};for(const v of NC)COLS[v]=css('--'+v);COLS.ti=css('--titulo');COLS.te=css('--texto');SOM.clear()};
const u32=(h,al=255)=>{h=h.replace('#','');if(h.length===3)h=[...h].map(x=>x+x).join('');const n=parseInt(h,16);return(al<<24|(n&255)<<16|(n>>8&255)<<8|n>>16)>>>0};
const MAPAS=[];
class Mapa{
  constructor(id,pinta,o={}){this.cv=$('#'+id);this.c=this.cv.getContext('2d');this.pinta=pinta;this.o=o;this.v=o.junto?o.junto.v:{k:.05,cx:0,cy:0};this.g=o.junto?o.junto.g:[];this.g.push(this);this.w=this.h=this.pend=0;this.de=new Map();this.ini='';MAPAS.push(this);this.oye()}
  PX(x,y){return[(x-this.v.cx)*this.v.k+this.w/2,(this.v.cy-y)*this.v.k+this.h/2]}
  MP(a,b){return[(a-this.w/2)/this.v.k+this.v.cx,this.v.cy-(b-this.h/2)/this.v.k]}
  get D(){return this.o.D?this.o.D():DAT}
  tam(){const r=this.cv.parentElement.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);if(!r.width||!r.height)return false;if(this.w===r.width&&this.h===r.height&&this.d===d)return true;this.w=r.width;this.h=r.height;this.d=d;this.cv.width=Math.round(r.width*d);this.cv.height=Math.round(r.height*d);return true}
  dibuja(){for(const m of this.g)if(!m.pend)m.pend=requestAnimationFrame(()=>{m.pend=0;if(!LIM||!m.D||!m.tam())return;const c=m.c;c.setTransform(m.d,0,0,m.d,0,0);c.globalAlpha=1;c.setLineDash([]);m.oc=[[0,0,62,152]];m.pinta(m,c,m.D)})}
  get f(){const D=this.D,v=this.v;return[v.k,((D.ox||0)-v.cx)*v.k+this.w/2,(v.cy-(D.oy||0))*v.k+this.h/2]}     // de metros UTM a pantalla
  get vb(){const D=this.D,[a,b]=this.MP(0,0),[c,d]=this.MP(this.w,this.h);return[a-(D.ox||0),d-(D.oy||0),c-(D.ox||0),b-(D.oy||0)]}
  caja(q,min=500,mar=1.12){this.tam();const w=Math.max(min,q[2]-q[0])*mar,h=Math.max(min,q[3]-q[1])*mar;this.v.cx=(q[0]+q[2])/2;this.v.cy=(q[1]+q[3])/2;this.v.k=Math.min(this.w/w,this.h/h)||.01;this.dibuja()}
  entero(){const D=this.D;if(!D)return;if(D.c){const b=LIM.de.get(D.c).b;this.caja([b[0]+D.ox,b[1]+D.oy,b[2]+D.ox,b[3]+D.oy])}else this.caja(D.b)}
  acerca(f,a=this.w/2,b=this.h/2){const[x,y]=this.MP(a,b),v=this.v;v.k=Math.max(.0014,Math.min(2.5,v.k*f));v.cx=x-(a-this.w/2)/v.k;v.cy=y+(b-this.h/2)/v.k;this.dibuja()}
  oye(){const cv=this.cv,de=this.de,v=this.v;let mov=0;
    cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);de.set(e.pointerId,[e.offsetX,e.offsetY]);if(de.size===1)mov=0;ocultaTT()});
    cv.addEventListener('pointermove',e=>{const p=de.get(e.pointerId),n=[e.offsetX,e.offsetY];if(!p){if(e.pointerType==='mouse'&&this.o.pasa)this.o.pasa(this,n[0],n[1],e);return}if(de.size===1){v.cx-=(n[0]-p[0])/v.k;v.cy+=(n[1]-p[1])/v.k;mov+=Math.abs(n[0]-p[0])+Math.abs(n[1]-p[1]);de.set(e.pointerId,n);this.dibuja()}
      else if(de.size===2){const o=[...de.entries()].find(q=>q[0]!==e.pointerId)[1],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(n[0]-o[0],n[1]-o[1]);mov=99;de.set(e.pointerId,n);if(d0>5)this.acerca(d1/d0,(n[0]+o[0])/2,(n[1]+o[1])/2)}});
    const fin=e=>{const h=de.has(e.pointerId);de.delete(e.pointerId);if(h&&e.type==='pointerup'&&mov<7&&!de.size&&this.o.toca)this.o.toca(this,e.offsetX,e.offsetY,e);else if(h)this.dibuja()};cv.addEventListener('pointerup',fin);cv.addEventListener('pointercancel',fin);cv.addEventListener('pointerleave',ocultaTT);
    // la rueda acerca solo con Ctrl o si ya se toco el mapa: asi no se traga el desplazamiento de la pagina
    cv.addEventListener('wheel',e=>{if(!this.o.fijo&&!e.ctrlKey&&document.activeElement!==cv)return;e.preventDefault();this.acerca(Math.exp(-e.deltaY*(e.ctrlKey?.008:.0016)),e.offsetX,e.offsetY)},{passive:false});
    cv.addEventListener('keydown',e=>{const k={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(k){v.cx+=k[0]*80/v.k;v.cy+=k[1]*80/v.k;this.dibuja();e.preventDefault()}else if(e.key==='+')this.acerca(1.4);else if(e.key==='-')this.acerca(1/1.4)})}}
const botonesZ=(e,m,otro)=>{e.innerHTML='<button aria-label="Acercar">+</button><button aria-label="Alejar">−</button><button aria-label="Ver todo" title="Ver todo"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.200" aria-hidden="true"><path d="M2 7V2h5M13 2h5v5M18 13v5h-5M7 18H2v-5"/></svg></button>';const b=$$('button',e);b[0].onclick=()=>m.acerca(1.6);b[1].onclick=()=>m.acerca(1/1.6);b[2].onclick=()=>{const a=[m.v.cx,m.v.cy,m.v.k].join();m.entero();if(a===[m.v.cx,m.v.cy,m.v.k].join()&&otro)otro(m)}};
const tt=$('#tt'),ocultaTT=()=>{tt.hidden=true},muestraTT=(h,e)=>{tt.innerHTML=h;tt.hidden=false;const r=tt.getBoundingClientRect();tt.style.left=Math.max(6,Math.min(innerWidth-r.width-6,e.clientX+14))+'px';tt.style.top=(e.clientY+r.height+24>innerHeight?e.clientY-r.height-12:e.clientY+16)+'px'};

// ---- limites: provincia, canton y parroquia. Clases: 0 costa, 1 parroquia, 2 canton, 3 provincia, 4 pais; +10 si es entre vecinos
function armaLim(j){const nada=[1e9,1e9,-1e9,-1e9],junta=(q,b)=>[Math.min(q[0],b[0]),Math.min(q[1],b[1]),Math.max(q[2],b[2]),Math.max(q[3],b[3])];
  const A=j.a.map(v=>{const a=new Int32Array(v.length-1);let x=0,y=0,b=nada;for(let i=1;i<v.length;i+=2){x+=v[i];y+=v[i+1];a[i-1]=x;a[i]=y;b=junta(b,[x,y,x,y])}return{k:v[0],a,b}}),cj=R=>R.flat().reduce((q,r)=>junta(q,A[r<0?~r:r].b),nada);
  const P=j.p.map((p,i)=>({i,c:p[0],n:p[1],u:p[2],x:p[3],y:p[4],R:p[6],b:cj(p[6])})),C=j.c.map(q=>({c:q[0],n:q[1],pr:q[2],x:q[3],y:q[4],R:q[6],b:cj(q[6]),P:P.filter(p=>p.c===q[0])}));
  for(const q of C)q.L=new Set(q.P.flatMap(p=>p.R.flat().map(r=>r<0?~r:r)));LIM={A,P,C,M:j.m,E:j.e,de:new Map(C.map(q=>[q.c,q]))}}
const cruza=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1],enB=(b,x,y)=>x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3];
function traza(c,R,f){for(const r of R){let p=0;for(const q of r){const a=LIM.A[q<0?~q:q].a,n=a.length;for(let s=0;s<n;s+=2){const i=q<0?n-2-s:s,u=f[0]*a[i]+f[1],v=f[2]-f[0]*a[i+1];p?c.lineTo(u,v):c.moveTo(u,v);p=1}}c.closePath()}}
function dentro(R,x,y){let d=false;for(const r of R)for(const q of r){const a=LIM.A[q<0?~q:q].a;for(let i=2;i<a.length;i+=2){const s=a[i-1],t=a[i+1];if((s>y)!==(t>y)&&x<(a[i]-a[i-2])*(y-s)/(t-s)+a[i-2])d=!d}}return d}
// los rios calculados siguen un poco mar adentro: se cortan en la linea de costa
function secar(D){const T=500,cel=new Set(),b=LIM.de.get(D.c).b,vb=[b[0]-3e3,b[1]-3e3,b[2]+3e3,b[3]+3e3],cv=(x,y)=>Math.floor(x/T)*1e5+Math.floor(y/T),tierra=(x,y)=>LIM.C.some(o=>enB(o.b,x,y)&&dentro(o.R,x,y));
  for(const q of LIM.A)if(q.k%10===0&&cruza(q.b,vb))for(let i=2;i<q.a.length;i+=2){const x=q.a[i-2],y=q.a[i-1],dx=q.a[i]-x,dy=q.a[i+1]-y,n=Math.ceil(Math.hypot(dx,dy)/T)||1;for(let j=0;j<=n;j++)for(const u of[-T,0,T])for(const v of[-T,0,T])cel.add(cv(x+dx*j/n+u,y+dy*j/n+v))}
  if(!cel.size)return;const X=D.x0,Y=D.y0-1e7,S=[];
  for(const l of D.LN){const a=l.a,E=[];let e=true,hay=false;for(let i=0;i<a.length;i+=2){const x=a[i]+X,y=a[i+1]+Y;if(cel.has(cv(x,y)))e=tierra(x,y);E.push(e);hay=hay||!e}if(!hay){S.push(l);continue}
    let p=[];E.forEach((s,i)=>{if(s)p.push(a[2*i],a[2*i+1]);if(i+1<E.length&&E[i+1]!==s&&s){if(p.length>2)S.push({k:l.k,a:Int32Array.from(p)});p=[]}});if(p.length>2)S.push({k:l.k,a:Int32Array.from(p)})}
  D.LN=S}

// ---- fondo: mar, vecinos, canton y relieve sombreado
const SOM=new Map();                                                                          // gris 128 = plano: se vuelve sombra o luz transparente, segun el tema
function relieve(n,m){const g=COM.som[n];if(!g)return null;const s=SOM.get(n);if(s)return s.im?s:null;const o={im:null,g};SOM.set(n,o);
  (async()=>{const b=EMB?new Blob([b64(EMB[n+'.webp'])],{type:'image/webp'}):await(await fetch(`som/${n}.webp?v=${HUE}`)).blob(),i=await createImageBitmap(b),z=document.createElement('canvas');z.width=i.width;z.height=i.height;const c=z.getContext('2d');c.drawImage(i,0,0);const d=c.getImageData(0,0,z.width,z.height),p=d.data,k=COLS.osc?.8:.62;
    for(let j=0;j<p.length;j+=4){const v=p[j]-128;p[j]=p[j+1]=p[j+2]=v<0?(COLS.osc?0:40):255;p[j+3]=Math.min(255,Math.abs(v)*(v<0?k*1.9:COLS.osc?.5:1.6))}c.putImageData(d,0,0);o.im=z;MAPAS.forEach(q=>q.dibuja())})().catch(()=>{});return null}
function suelo(m,c,D,som,antes){const f=m.f,vb=m.vb,q=D.c&&LIM.de.get(D.c);c.fillStyle=COLS.mar;c.fillRect(0,0,m.w,m.h);c.fillStyle=COLS.fuera;
  c.beginPath();for(const[p,A]of LIM.E)if(!/^(08|13)$/.test(p))for(const a of A)a.forEach(([x,y],i)=>{const u=f[0]*x*100+f[1],v=f[2]-f[0]*(y*100-1e7);i?c.lineTo(u,v):c.moveTo(u,v)});c.fill();
  c.beginPath();for(const o of LIM.C)if(o!==q&&cruza(o.b,vb))traza(c,o.R,f);c.fill('evenodd');if(q){c.beginPath();traza(c,q.R,f);c.fillStyle=COLS.mapa;c.fill('evenodd')}
  if(antes)antes(f);const s=relieve(som||D.c,m);if(s){const[x0,y1,r,w,h]=s.g;c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';c.drawImage(s.im,f[0]*x0+f[1],f[2]-f[0]*(y1-1e7),w*r*f[0],h*r*f[0])}}
const linea=(m,c,a)=>{const v=m.v,X=m.w/2-v.cx*v.k,Y=m.h/2+v.cy*v.k;c.moveTo(a[0]*v.k+X,Y-a[1]*v.k);for(let j=2;j<a.length;j+=2)c.lineTo(a[j]*v.k+X,Y-a[j+1]*v.k)};
function rios(m,c,D){const k=m.v.k;c.lineJoin=c.lineCap='round';for(const t of[0,1,2]){if((t===0&&k<.035)||(t===1&&k<.008))continue;c.beginPath();for(const l of D.LN)if(l.k===t)linea(m,c,l.a);c.strokeStyle=t?COLS.rio:COLS.rio2;c.lineWidth=[.8,Math.max(.8,Math.min(2.5,k*14)),Math.max(1.3,Math.min(5,k*40))][t];c.stroke()}}
function vias(m,c,D){const k=m.v.k,[xa,ya]=m.MP(0,0),[xb,yb]=m.MP(m.w,m.h),vb=[xa,yb,xb,ya],S=[];c.lineJoin=c.lineCap='round';
  for(const t of[2,1,0]){if(t===2&&k<.03)continue;const V=D.VI.filter(l=>l.k===t&&cruza(l.b,vb));c.beginPath();for(const l of V)linea(m,c,l.a);const w=[2.1,1.5,.9][t]*(k>.15?1.8:k>.05?1.35:1);c.strokeStyle=COLS.via;c.globalAlpha=t===2?.62:1;c.lineWidth=t===2?w:w+1.3;c.stroke();c.globalAlpha=1;if(t<2){c.strokeStyle=COLS['via-c'];c.lineWidth=w-.5;c.stroke()}
    for(const l of V)if(l.r&&t<2)S.push(l)}
  m.esc=S}
function escudos(m,c){const P=[];c.font='600 11px '+COLS.te;c.textAlign='center';c.textBaseline='middle';for(const l of(m.esc||[]).sort((a,b)=>b.a.length-a.a.length)){const n=l.a.length>>2,r=l.r.split(';')[0];const[u,v]=m.PX(l.a[2*n],l.a[2*n+1]);if(u<30||v<14||u>m.w-30||v>m.h-14||P.some(p=>Math.hypot(p[0]-u,p[1]-v)<(p[2]===r?230:70)))continue;const w=c.measureText(r).width/2+5,b=[u-w,v-9,u+w,v+9];if(m.oc.some(o=>cruza(o,b)))continue;P.push([u,v,r]);m.oc.push(b);c.fillStyle=COLS.papel;c.strokeStyle=COLS.via;c.lineWidth=1.2;c.beginPath();c.roundRect?c.roundRect(u-w,v-8,2*w,16,3):c.rect(u-w,v-8,2*w,16);c.fill();c.stroke();c.fillStyle=COLS.tinta;c.fillText(r,u,v+.5);if(P.length>7)break}}
const TRA={1:[1.2,[6,4]],2:[2,[]],3:[2.6,[16,4,2,4]],4:[3,[9,5]]};
function limites(m,c,D,fino){const f=m.f,vb=m.vb,L=D.c?LIM.de.get(D.c).L:null;c.lineCap='butt';c.lineJoin='round';
  for(const k of[10,0,12,13,14,1,2,3,4]){const e=TRA[k%10];if(!L&&k===1)continue;const P=[new Path2D(),new Path2D()];let hay=0;LIM.A.forEach((q,j)=>{if(q.k!==k||!cruza(q.b,vb)||(k===1&&!L.has(j)))return;const a=q.a,p=P[!L||L.has(j)?0:1];for(let i=0;i<a.length;i+=2){const u=f[0]*a[i]+f[1],v=f[2]-f[0]*a[i+1];i?p.lineTo(u,v):p.moveTo(u,v)}hay=1});if(!hay)continue;
    if(!L&&k>10){c.strokeStyle=COLS.tinta;c.globalAlpha=.3;c.lineWidth=.8;c.stroke(P[0]);c.globalAlpha=1;continue}
    if(!e){c.strokeStyle=COLS.rio;c.lineWidth=1.1;P.forEach(p=>c.stroke(p));continue}
    c.strokeStyle=COLS.mapa;c.globalAlpha=.75;c.lineWidth=e[0]+2.2;c.stroke(P[0]);c.globalAlpha=1;c.setLineDash(e[1]);c.strokeStyle=k%10===1?COLS.lim:COLS.tinta;c.lineWidth=e[0]*(fino?.6:1);c.stroke(P[0]);if(L){c.lineWidth=.8;c.globalAlpha=.5;c.stroke(P[1]);c.globalAlpha=1}c.setLineDash([])}}
// nombre que no choca con otro ya puesto
function rotulo(m,c,t,u,v,font,col,o={}){if(u<0||v<0||u>m.w||v>m.h)return false;c.font=font;const T=[].concat(t),z=parseFloat(font.match(/([\d.]+)px/)[1]),al=z*1.15,v0=v-(T.length-1)*al/2,an=T.map(l=>c.measureText(l).width/2+3);if(o.dentro){const mx=Math.max(...an);u=Math.max(mx+4,Math.min(m.w-mx-4,u))}
  const B=T.map((l,i)=>[u-an[i],v0+i*al-z*.55-1,u+an[i],v0+i*al+z*.55+1]);if(!o.fuerza&&B.some(b=>b[0]<0||b[2]>m.w||b[1]<-3||b[3]>m.h+3||m.oc.some(q=>cruza(q,b))))return false;m.oc.push(...B);c.lineWidth=o.halo||3.5;c.lineJoin='round';c.strokeStyle=o.fondo||COLS.mapa;c.textAlign='center';c.textBaseline='middle';T.forEach((l,i)=>c.strokeText(l,u,v0+i*al));c.fillStyle=col;T.forEach((l,i)=>c.fillText(l,u,v0+i*al));return true}
const parte=(t,n=15)=>{if(t.length<=n||!t.includes(' '))return t;const w=t.split(' ');let a='',m=1e9,r=t;for(let i=1;i<w.length;i++){a=w.slice(0,i).join(' ');const b=w.slice(i).join(' '),d=Math.max(a.length,b.length);if(d<m){m=d;r=[a,b]}}return r};
function nombres(m,c,D){const f=m.f,k=m.v.k;for(const p of D.PQ){const an=(p.b[2]-p.b[0])*k;if(an<46)continue;const[u,v]=[f[0]*p.x+f[1],f[2]-f[0]*p.y];rotulo(m,c,parte(p.n),u,v,`700 ${an>130?14.5:13}px `+COLS.ti,COLS['lim-t'])}
  for(const l of D.lab){if((l[3]===1&&k<.02)||(l[3]===2&&k<.05)||(l[3]===3&&k<.1))continue;const[u,v]=m.PX(l[1],l[2]);rotulo(m,c,l[0],u,v,(l[3]?'500 11.5px ':'600 14px ')+COLS.te,COLS.tinta2)}
  const q=LIM.de.get(D.c);for(const o of LIM.C)if(o!==q&&(o.b[2]-o.b[0])*k>70)rotulo(m,c,parte(o.n).toString().includes(',')?parte(o.n).map(x=>x.toUpperCase()):o.n.toUpperCase(),f[0]*o.x+f[1],f[2]-f[0]*o.y,'600 11px '+COLS.te,COLS.tinta2,{fondo:COLS.fuera})}
function escala(m,c){const k=m.v.k,s=[20,50,100,200,500,1e3,2e3,5e3,1e4,2e4,5e4,1e5].find(q=>q*k>=62)||1e5,w=s*k,y=m.h-14;c.fillStyle=COLS.tinta;c.fillRect(12,y,w,2.5);c.fillRect(12,y-6,2,8.500);c.fillRect(10+w,y-6,2,8.500);c.font='600 12px '+COLS.te;c.textAlign='left';c.textBaseline='alphabetic';c.lineWidth=3;c.strokeStyle=COLS.mapa;const t=s>=1e3?s/1e3+' km':s+' m';c.strokeText(t,18,y-5);c.fillText(t,18,y-5)}
// ---- puntos de 30 m: val[i] entre 1 y 254; el numero menor gana cuando varios caen en el mismo sitio de la pantalla
const TMP=document.createElement('canvas'),tx=TMP.getContext('2d');
function puntos(m,c,D,Q,val,lut,al=1,gordo=0){const k=m.v.k,g=D.g,[xa,ya]=m.MP(0,0),[xb,yb]=m.MP(m.w,m.h),c0=Math.max(0,Math.floor((xa-g[0])/30)),c1=Math.min(g[2],Math.ceil((xb-g[0])/30)),r0=Math.max(0,Math.floor((g[1]-ya)/30)),r1=Math.min(g[3],Math.ceil((g[1]-yb)/30));if(c1<=c0||r1<=r0)return;
  const s=Math.max(1,Math.round(1/(30*k*m.d))),W=Math.ceil((c1-c0)/s),A=Math.ceil((r1-r0)/s),im=new ImageData(W,A),p=new Uint32Array(im.data.buffer),z=new Uint8Array(W*A),col=Q.col,row=Q.row,n=col.length;
  for(let i=0;i<n;i++){const v=val?val[i]:1;if(!v)continue;const x=col[i],y=row[i];if(x<c0||x>=c1||y<r0||y>=r1)continue;const j=((y-r0)/s|0)*W+((x-c0)/s|0);if(!z[j]||v<z[j]){z[j]=v;p[j]=lut[v]}}
  TMP.width=W;TMP.height=A;tx.putImageData(im,0,0);const[u,v]=m.PX(g[0]+c0*30,g[1]-r0*30);c.imageSmoothingEnabled=false;c.globalAlpha=al;for(const[a,b]of gordo?[[0,0],[gordo,0],[-gordo,0],[0,gordo],[0,-gordo]]:[[0,0]])c.drawImage(TMP,u+a,v+b,W*s*30*k,A*s*30*k);c.globalAlpha=1}
// manzanas (poligonos) y poblados del campo (circulos)
const rr=p=>Math.max(3.5,Math.min(22,Math.sqrt(p)*.55)),orilla=(m,c,D,i)=>{const a=D.P[i];if(a){linea(m,c,a);c.closePath()}else{const[u,v]=m.PX(D.px[i],D.py[i]),r=rr(D.p[i])*(m.v.k<.02?.6:1);c.moveTo(u+r,v);c.arc(u,v,r,0,7)}};
function visto(m,D){const[x0,y1]=m.MP(0,0),[x1,y0]=m.MP(m.w,m.h);return i=>{const b=D.B[i];return b?b[2]>=x0&&b[0]<=x1&&b[3]>=y0&&b[1]<=y1:D.p[i]>0&&D.px[i]>x0-800&&D.px[i]<x1+800&&D.py[i]>y0-800&&D.py[i]<y1+800}}
function manzanas(m,c,D,tono){const ve=visto(m,D),G=new Map(),sin=[];for(let i=0;i<D.id.length;i++){if(!ve(i))continue;const t=tono(i);if(!t){sin.push(i);continue}let g=G.get(t);if(!g)G.set(t,g=[[],[]]);g[D.P[i]?0:1].push(i)}
  // sin dato: solo el contorno, para que la ciudad no desaparezca
  if(sin.length&&m.v.k>.03){c.beginPath();for(const i of sin)orilla(m,c,D,i);c.strokeStyle=COLS.tinta2;c.globalAlpha=.5;c.lineWidth=.7;c.stroke();c.globalAlpha=1}
  for(const[t,g]of G){c.beginPath();for(const i of g[0])orilla(m,c,D,i);c.fillStyle=t;c.fill();if(m.v.k>.1){c.strokeStyle=COLS.mapa;c.lineWidth=.9;c.stroke()}}
  for(const[t,g]of G){if(!g[1].length)continue;c.beginPath();for(const i of g[1])orilla(m,c,D,i);c.globalAlpha=.88;c.fillStyle=t;c.fill();c.globalAlpha=1;c.lineWidth=.9;c.strokeStyle=COLS.tinta2;c.stroke()}}
function toca(m,D,a,b){const[x,y]=m.MP(a,b);for(let i=0;i<D.id.length;i++)if(!D.P[i]&&D.p[i]>0){const[u,v]=m.PX(D.px[i],D.py[i]);if(Math.hypot(u-a,v-b)<=rr(D.p[i])+3)return i}
  for(let i=0;i<D.id.length;i++){const q=D.B[i];if(!q||x<q[0]||x>q[2]||y<q[1]||y>q[3])continue;const p=D.P[i];let d=false;for(let j=0,k=p.length-2;j<p.length;k=j,j+=2)if((p[j+1]>y)!==(p[k+1]>y)&&x<(p[k]-p[j])*(y-p[j+1])/(p[k+1]-p[j+1])+p[j])d=!d;if(d)return i}
  let r=16,w=-1;for(let i=0;i<D.id.length;i++)if(D.P[i]){const[u,v]=m.PX(D.px[i],D.py[i]),d=Math.hypot(u-a,v-b);if(d<r){r=d;w=i}}return w}
// lugares reportados: A nombre oficial, B referencia
const LET={'Inundación':'I','Deslizamiento':'D','Erosión del río':'E','Hundimiento':'H','Vendaval':'V','Lluvias intensas':'L','Aluvión':'A'};
function marcas(m,c,D,que,letra){const G=new Map();D.rp.forEach((r,j)=>{if(que&&!que.includes(r.q))return;r.x.forEach(x=>{const k=x[1]+','+x[2];const g=G.get(k)||{x,j:[]};g.j.push(j);G.set(k,g)})});m.mk=[];
  for(const{x,j}of G.values()){const[u,v]=m.PX(x[1],x[2]);if(u<-9||v<-9||u>m.w+9||v>m.h+9)continue;m.mk.push([u,v,j,x[3]]);const r=letra?8.5:6;c.beginPath();c.arc(u,v,r,0,7);c.fillStyle=x[3]==='A'?COLS.prep:COLS.papel;c.fill();if(x[3]!=='A'){c.beginPath();c.arc(u,v,r,1.57,4.71);c.fillStyle=COLS.prep;c.fill();c.beginPath();c.arc(u,v,r,0,7)}c.lineWidth=letra?1.6:2;c.strokeStyle=COLS.osc&&letra?'#251b00':COLS.tinta;c.stroke();if(letra){c.font='700 11.5px '+COLS.ti;c.textAlign='center';c.textBaseline='middle';c.fillStyle=x[3]!=='A'&&COLS.osc?COLS.tinta:'#251b00';c.fillText(LET[D.rp[j[0]].q]||'·',u,v+.5)}}}
const cercaM=(m,a,b,r=11)=>{let w=null,d=r;for(const q of m.mk||[]){const e=Math.hypot(q[0]-a,q[1]-b);if(e<d){d=e;w=q}}return w};
const PAR=new Map();function parrDe(D,x,y){const q=D.PQ.find(p=>enB(p.b,x-D.ox,y-D.oy)&&dentro(p.R,x-D.ox,y-D.oy));return q?q.n:''}
