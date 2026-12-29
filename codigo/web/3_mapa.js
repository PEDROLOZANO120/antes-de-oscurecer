// ================= Mapa de manzanas (dibujado aqui mismo, sin internet)
const M={k:.05,cx:0,cy:0,w:0,h:0,sel:-1,ed:null,tramo:-1,pend:0};const cv=$('#mapa'),cx=cv.getContext('2d');
const PX=(x,y)=>[(x-M.cx)*M.k+M.w/2,(M.cy-y)*M.k+M.h/2],MP=(a,b)=>[(a-M.w/2)/M.k+M.cx,M.cy-(b-M.h/2)/M.k];
let COLS={};const colores=()=>{COLS={};for(const v of['n0','n1','n2','n3','agua','agua2','tinta','tinta2','papel','mapa','accion','linea','marca','salir','mar','fuera','lim','lim-t'])COLS[v]=css('--'+v)};
function tam(){const r=cv.parentElement.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);if(!r.width)return;M.w=r.width;M.h=r.height;cv.width=Math.round(r.width*d);cv.height=Math.round(r.height*d);cx.setTransform(d,0,0,d,0,0);dibuja()}
function dibuja(){if(M.pend)return;M.pend=requestAnimationFrame(()=>{M.pend=0;_dib()})}
const rr=p=>Math.max(4,Math.min(26,Math.sqrt(p)*.62));
function _dib(){
  const D=DAT;if(!D||!M.w)return;const c=cx,[x0,y1]=MP(0,0),[x1,y0]=MP(M.w,M.h),S=sectores(),enS=new Map();S.forEach((s,j)=>s.i.forEach(i=>enS.set(i,j)));const ed=M.ed?new Set(M.ed.i):null;
  const f=[M.k,(D.ox-M.cx)*M.k+M.w/2,(M.cy-D.oy)*M.k+M.h/2],vb=[x0-D.ox,y0-D.oy,x1-D.ox,y1-D.oy];pintaFondo(c,f,vb);
  // rios y quebradas
  c.lineJoin=c.lineCap='round';for(const k of[0,1,2]){if(k===0&&M.k<.03)continue;c.beginPath();for(const l of D.LN){if(l.k!==k)continue;const a=l.a;let[u,v]=PX(a[0],a[1]);c.moveTo(u,v);for(let j=2;j<a.length;j+=2){[u,v]=PX(a[j],a[j+1]);c.lineTo(u,v)}}c.strokeStyle=k?COLS.agua:COLS.agua2;c.lineWidth=[1,Math.max(1,Math.min(3.5,M.k*22)),Math.max(2,Math.min(9,M.k*60))][k];c.stroke()}
  // manzanas
  const poly=i=>{const a=D.P[i];let[u,v]=PX(a[0],a[1]);c.moveTo(u,v);for(let j=2;j<a.length;j+=2)c.lineTo((a[j]-M.cx)*M.k+M.w/2,(M.cy-a[j+1])*M.k+M.h/2);c.closePath()},ve=i=>{const b=D.B[i];return b&&b[2]>=x0&&b[0]<=x1&&b[3]>=y0&&b[1]<=y1};
  for(const n of[0,1,2,3]){c.beginPath();for(let i=0;i<D.id.length;i++)if(D.nv[i]===n&&D.P[i]&&ve(i))poly(i);c.fillStyle=COLS['n'+n];c.fill();if(M.k>.12){c.strokeStyle=COLS.mapa;c.lineWidth=1;c.stroke()}}
  // poblados rurales
  for(let i=D.id.length-1;i>=0;i--)if(!D.P[i]&&D.p[i]>0){const[u,v]=PX(D.px[i],D.py[i]);if(u<-30||v<-30||u>M.w+30||v>M.h+30)continue;c.beginPath();c.arc(u,v,rr(D.p[i])*(M.k<.02?.6:1),0,7);c.globalAlpha=.86;c.fillStyle=COLS['n'+D.nv[i]];c.fill();c.globalAlpha=1;c.lineWidth=1;c.strokeStyle=COLS.tinta2;c.stroke()}
  pintaLim(c,f,vb);
  // tramos a limpiar
  if(TAB==='maquinas')D.qb.forEach((q,j)=>{const a=q[11];c.beginPath();for(let k=0;k<a.length;k+=2){const[u,v]=PX(a[k],a[k+1]);k?c.lineTo(u,v):c.moveTo(u,v)}c.strokeStyle=j===M.tramo?COLS.salir:COLS.accion;c.lineWidth=j===M.tramo?9:6;c.stroke();const[u,v]=PX(q[0],q[1]);c.beginPath();c.arc(u,v,j===M.tramo?15:12,0,7);c.fillStyle=j===M.tramo?COLS.salir:COLS.accion;c.fill();c.fillStyle=j===M.tramo?'#fff':css('--accion-t');c.font='700 13px '+css('--titulo');c.textAlign='center';c.textBaseline='middle';c.fillText(j+1,u,v+.5)});
  // sectores marcados
  else{const ha=(s,act)=>{const h=casco(s.i);if(h.length>2){let mx=0,my=0;for(const p of h){mx+=p[0];my+=p[1]}mx/=h.length;my/=h.length;c.beginPath();h.forEach((p,j)=>{const[u,v]=PX(p[0],p[1]),[a,b]=PX(mx,my),d=Math.hypot(u-a,v-b)||1,f=1+7/d;j?c.lineTo(a+(u-a)*f,b+(v-b)*f):c.moveTo(a+(u-a)*f,b+(v-b)*f)});c.closePath();c.globalAlpha=act?.16:.08;c.fillStyle=COLS.marca;c.fill();c.globalAlpha=1;c.lineWidth=5;c.strokeStyle=COLS.papel;c.stroke();c.lineWidth=act?3.200:2.200;c.strokeStyle=COLS.marca;c.stroke()}for(const i of s.i)if(!D.P[i]){const[u,v]=PX(D.px[i],D.py[i]);c.beginPath();c.arc(u,v,rr(D.p[i])+5,0,7);c.lineWidth=5;c.strokeStyle=COLS.papel;c.stroke();c.lineWidth=2.400;c.strokeStyle=COLS.marca;c.stroke()}};
    const borde=(I,col,w)=>{for(const[lw,co]of[[w+3,COLS.papel],[w,col]]){c.beginPath();for(const i of I){if(D.P[i]){if(ve(i))poly(i)}else{const[u,v]=PX(D.px[i],D.py[i]);const r=rr(D.p[i])+3;c.moveTo(u+r,v);c.arc(u,v,r,0,7)}}c.lineWidth=lw;c.strokeStyle=co;c.stroke()}};
    const w=M.k<.03?1.5:M.k<.1?2.2:3;S.forEach((s,j)=>{if(M.ed&&M.ed.j===j)return;if(M.k>.13)borde(s.i,COLS.marca,j===M.abierto?2.600:1.500);else ha(s,j===M.abierto)});if(ed)borde([...ed],COLS.accion,w+1.5)}
  if(M.sel>=0){c.beginPath();if(D.P[M.sel])poly(M.sel);else{const[u,v]=PX(D.px[M.sel],D.py[M.sel]);c.arc(u,v,rr(D.p[M.sel])+6,0,7)}c.lineWidth=4;c.strokeStyle=COLS.accion;c.stroke()}
  // punto de encuentro del elegido
  const pe=[];if(TAB!=='maquinas'){if(M.sel>=0&&D.ep[M.sel]>=0)pe.push([D.ep[M.sel],D.px[M.sel],D.py[M.sel]]);else if(M.abierto!=null&&S[M.abierto])encuentros(S[M.abierto]).slice(0,2).forEach(e=>pe.push([e.r,e.x,e.y]))}
  for(const[r,x,y]of pe){const q=D.ref[r],[u,v]=PX(q[1],q[2]),[a,b]=PX(x,y);c.setLineDash([6,5]);c.beginPath();c.moveTo(a,b);c.lineTo(u,v);c.lineWidth=2.500;c.strokeStyle=COLS.accion;c.stroke();c.setLineDash([]);c.beginPath();c.rect(u-9,v-9,18,18);c.fillStyle=COLS.accion;c.fill();c.fillStyle=css('--accion-t');c.font='700 13px '+css('--titulo');c.textAlign='center';c.textBaseline='middle';c.fillText('E',u,v+1)}
  // nombres
  const oc=[[0,0,110,86],[M.w-62,0,M.w,164]],vis=new Set(),rot=(t,u,v,f,co,fz,en)=>{if(u<0||v<0||u>M.w||v>M.h)return;c.font=f;const T=[].concat(t),z=parseFloat(f.match(/([\d.]+)px/)[1]),al=z*1.16,v0=v-(T.length-1)*al/2,an=T.map(l=>c.measureText(l).width/2+4),mx=Math.max(...an);if(en)u=Math.max(mx,Math.min(M.w-mx,u));const B=T.map((l,i)=>[u-an[i],v0+i*al-z*.55-2,u+an[i],v0+i*al+z*.55+2]);if(!fz&&B.some(b=>oc.some(o=>o[0]<b[2]&&o[2]>b[0]&&o[1]<b[3]&&o[3]>b[1])))return;oc.push(...B);c.lineWidth=4;c.strokeStyle=COLS.mapa;c.textAlign='center';c.textBaseline='middle';T.forEach((l,i)=>c.strokeText(l,u,v0+i*al));c.fillStyle=co;T.forEach((l,i)=>c.fillText(l,u,v0+i*al));return 1};
  if(TAB!=='maquinas')S.map((s,j)=>({s,j})).sort((a,b)=>(b.j===M.abierto)-(a.j===M.abierto)).forEach(({s,j})=>{if(!s.i.length||(M.k<.018&&j!==M.abierto))return;let x=0,y=1e9,n=0;for(const i of s.i){x+=D.px[i];y=Math.min(y,D.B[i]?D.B[i][1]:D.py[i]);n++}const[u,v]=PX(x/n,y);rot(s.n,u,v+13,'700 15px '+css('--titulo'),COLS.tinta,j===M.abierto)});
  try{c.letterSpacing='1px'}catch(e){}
  for(const o of nombresLim(f,vb)){const t=(o.t===2?'Cantón ':'').concat(o.n).toUpperCase();const e=o.v>=9&&encaja(t,o,o.t===1?11.5:12.5,o.t===1?11.5:12.5,.085,600,2.3);if(!e)continue;if(rot(e.L,o.x,o.y,(o.t===0?'italic 500 13px ':o.t===1?'600 11.5px ':'600 12.5px ')+css('--texto'),o.t===0?COLS.agua:o.t===1?COLS['lim-t']:COLS.tinta2,0,1))vis.add(o.n)}
  try{c.letterSpacing='0px'}catch(e){}
  for(const l of D.lab){if((l[3]===1&&M.k<.018)||(l[3]===2&&M.k<.04)||(l[3]===3&&M.k<.09))continue;const[u,v]=PX(l[1],l[2]);rot(l[0],u,v,(l[3]?'500 12px ':'600 15px ')+css('--texto'),COLS.tinta2)}
  if(M.k>.35)D.ref.forEach(r=>{if(r[3]===1||!r[0])return;const[u,v]=PX(r[1],r[2]);rot(r[0].slice(0,34),u,v,'400 11px '+css('--texto'),COLS.tinta2)});
  // escala
  const m=[50,100,200,500,1e3,2e3,5e3,1e4,2e4].find(q=>q*M.k>=64)||2e4,lw=m*M.k;c.fillStyle=COLS.tinta;c.fillRect(12,14,lw,3);c.fillRect(12,10,2,11);c.fillRect(10+lw,10,2,11);c.font='600 12px '+css('--texto');c.textAlign='left';c.textBaseline='top';c.lineWidth=3;c.strokeStyle=COLS.mapa;const tx=m>=1e3?m/1e3+' km':m+' m';c.strokeText(tx,14,22);c.fillText(tx,14,22);
  // norte; y donde se esta, cuando el nombre no se alcanza a ver en el mapa
  c.beginPath();c.moveTo(20,44);c.lineTo(27,64);c.lineTo(20,59);c.lineTo(13,64);c.closePath();c.fill();c.font='700 12px '+css('--texto');c.textAlign='center';c.strokeText('N',20,68);c.fillText('N',20,68);
  const [mx,my]=[M.cx-D.ox,M.cy-D.oy],aq=donde(mx,my);if(aq&&!vis.has(aq.replace(/^(Parroquia|Cantón) /,''))){c.textAlign='left';c.font='600 13px '+css('--texto');c.lineWidth=4;c.strokeText(aq,36,49);c.fillText(aq,36,49)}}
const CAS=new WeakMap();function casco(I){let h=CAS.get(I);if(h)return h;const Q=[];for(const i of I){const a=DAT.P[i];if(a)for(let j=0;j<a.length;j+=2)Q.push([a[j],a[j+1]])}Q.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const g=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),mitad=P=>{const r=[];for(const p of P){while(r.length>1&&g(r.at(-2),r.at(-1),p)<=0)r.pop();r.push(p)}r.pop();return r};h=Q.length>2?[...mitad(Q),...mitad(Q.reverse())]:[];CAS.set(I,h);return h}
function encuadra(I,min,ex=[]){const D=DAT;if(!I||!I.length)return;let q=[1e9,1e9,-1e9,-1e9];for(const i of I){const b=D.B[i]||[D.px[i]-250,D.py[i]-250,D.px[i]+250,D.py[i]+250];q=[Math.min(q[0],b[0]),Math.min(q[1],b[1]),Math.max(q[2],b[2]),Math.max(q[3],b[3])]}for(const[x,y]of ex)q=[Math.min(q[0],x),Math.min(q[1],y),Math.max(q[2],x),Math.max(q[3],y)];caja(q,min)}
function caja(q,min=500){const w=Math.max(min,q[2]-q[0])*1.25,h=Math.max(min,q[3]-q[1])*1.25;M.cx=(q[0]+q[2])/2;M.cy=(q[1]+q[3])/2;M.k=Math.min(M.w/w,M.h/h)||.05;dibuja()}
// al abrir: los sectores o, si no hay, el poblado con mas gente en peligro mayor. El boton de encuadre alterna con el canton entero
let casa='';const foto=()=>[M.cx,M.cy,M.k].join();
function vistaIni(){const D=DAT,S=sectores(),I=S.flatMap(s=>s.i).filter(i=>D.u[i]);if(I.length>3)encuadra(I,1800);else{const o=poblados(D)[0],x=o?o.x:D.z[0][6],y=o?o.y:D.z[0][7],l=o?Math.max(700,Math.min(1700,Math.max(o.b[2]-o.b[0],o.b[3]-o.b[1])/2)):1700;caja([x-l,y-l,x+l,y+l])}casa=foto()}
function vistaCan(){const b=LIM.de.get(DAT.c).b,D=DAT;caja([b[0]+D.ox,b[1]+D.oy,b[2]+D.ox,b[3]+D.oy])}
function acerca(f,a=M.w/2,b=M.h/2){const[x,y]=MP(a,b);M.k=Math.max(.004,Math.min(2.5,M.k*f));M.cx=x-(a-M.w/2)/M.k;M.cy=y+(b-M.h/2)/M.k;dibuja()}
function toca(a,b){const D=DAT,[x,y]=MP(a,b);for(let i=0;i<D.id.length;i++)if(!D.P[i]&&D.p[i]>0){const[u,v]=PX(D.px[i],D.py[i]);if(Math.hypot(u-a,v-b)<=rr(D.p[i])+4)return i}
  for(let i=0;i<D.id.length;i++){const q=D.B[i];if(!q||x<q[0]||x>q[2]||y<q[1]||y>q[3])continue;const p=D.P[i];let d=false;for(let j=0,k=p.length-2;j<p.length;k=j,j+=2)if((p[j+1]>y)!==(p[k+1]>y)&&x<(p[k]-p[j])*(y-p[j+1])/(p[k+1]-p[j+1])+p[j])d=!d;if(d)return i}
  let m=16,w=-1;for(let i=0;i<D.id.length;i++)if(D.P[i]){const[u,v]=PX(D.px[i],D.py[i]),d=Math.hypot(u-a,v-b);if(d<m){m=d;w=i}}return w}
// dedos y raton
const DE=new Map();let mov=0,pz=0;
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);DE.set(e.pointerId,[e.offsetX,e.offsetY]);if(DE.size===1)mov=0});
cv.addEventListener('pointermove',e=>{const p=DE.get(e.pointerId);if(!p)return;const n=[e.offsetX,e.offsetY];if(DE.size===1){M.cx-=(n[0]-p[0])/M.k;M.cy+=(n[1]-p[1])/M.k;mov+=Math.abs(n[0]-p[0])+Math.abs(n[1]-p[1]);DE.set(e.pointerId,n);dibuja()}
  else if(DE.size===2){const o=[...DE.entries()].find(q=>q[0]!==e.pointerId)[1],d0=Math.hypot(p[0]-o[0],p[1]-o[1]),d1=Math.hypot(n[0]-o[0],n[1]-o[1]);mov=99;DE.set(e.pointerId,n);if(d0>5)acerca(d1/d0,(n[0]+o[0])/2,(n[1]+o[1])/2)}});
const suelta=e=>{const h=DE.has(e.pointerId);DE.delete(e.pointerId);if(h&&e.type==='pointerup'&&mov<7&&!DE.size)clicMapa(e.offsetX,e.offsetY)};cv.addEventListener('pointerup',suelta);cv.addEventListener('pointercancel',suelta);
cv.addEventListener('wheel',e=>{e.preventDefault();acerca(Math.exp(-e.deltaY*.0016),e.offsetX,e.offsetY)},{passive:false});
cv.addEventListener('keydown',e=>{const k={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(k){M.cx+=k[0]*80/M.k;M.cy+=k[1]*80/M.k;dibuja();e.preventDefault()}else if(e.key==='+')acerca(1.4);else if(e.key==='-')acerca(1/1.4)});
$('#z-mas').onclick=()=>acerca(1.6);$('#z-men').onclick=()=>acerca(1/1.6);$('#z-tod').onclick=()=>{const a=foto(),ya=a===casa;if(TAB==='maquinas')vistaTramos();else{const I=sectores().flatMap(s=>s.i);I.length?encuadra(I,1800):vistaIni()}if(ya||a===foto())vistaCan()};
function clicMapa(a,b){
  const n0=M.ed&&M.ed.i.length;
  if(TAB==='maquinas'){let m=22,w=-1;DAT.qb.forEach((q,j)=>{const[u,v]=PX(q[0],q[1]),d=Math.hypot(u-a,v-b);if(d<m){m=d;w=j}});if(w>=0)verTramo(w);return}
  if(M.ed){const D=DAT,s=new Set(M.ed.i);if(M.ed.r){const[x,y]=MP(a,b),I=[];for(let i=0;i<D.id.length;i++)if(D.p[i]>0&&Math.hypot(D.px[i]-x,D.py[i]-y)<=M.ed.r)I.push(i);const t=toca(a,b);if(t>=0&&D.p[t]>0&&!I.includes(t))I.push(t);const q=I.length&&I.every(i=>s.has(i));I.forEach(i=>q?s.delete(i):s.add(i))}else{const i=toca(a,b);if(i>=0&&D.p[i]>0)s.has(i)?s.delete(i):s.add(i)}M.ed.i=[...s];M.ed.av=s.size===n0?'Ahí no hay manzanas con gente. Acerque el mapa y toque encima de las casas.':'';barraEd();dibuja();return}
  const i=toca(a,b);verManzana(i)}
const TREF={0:'',2:'Escuela o colegio',3:'Iglesia o templo',4:'Casa comunal o coliseo'};
function cerca(i){const D=DAT,a=[];if(D.rf[i]>=0&&D.ref[D.rf[i]][0])a.push(`a ${nf(D.rd[i])} m de ${D.ref[D.rf[i]][0]}`);if(D.ob[i]>=0&&D.ref[D.ob[i]][0])a.push(D.ref[D.ob[i]][0]);return a.join(' · ')||'Sin referencia cercana'}
function porque(i){const D=DAT,a=[];if(D.nl[i]>0)a.push(`Ladera: ${D.H[i]>0?`unos ${nf(D.H[i])} m de desnivel`:'pendiente'}${D.ag[i]>0?`, ${nf(D.ag[i])}° de inclinación`:''}`);if(D.nq[i]>0)a.push(`Quebrada a unos ${nf(Math.max(D.dm[i],10))} m${D.am[i]>0?`; recoge agua de ${nf(D.am[i],1)} km²`:''}`);if(D.nr[i]>0)a.push('Río grande cerca y casi al mismo nivel');return a}
// en la ficha de una manzana, uno o dos no se dicen con numero exacto: podria saberse de quien se habla
const poc=(n,u='',v='')=>(n>0&&n<3?`1 o 2 ${v}`:pl(n,u,v)).trim();
function verManzana(i){M.sel=i;const f=$('#ficha'),D=DAT;if(i<0){f.hidden=true;dibuja();return}const S=sectores(),j=S.findIndex(s=>s.i.includes(i)),e=D.ep[i],w=porque(i);
  f.innerHTML=`<button class="x" aria-label="Cerrar">×</button><h3>${D.u[i]?'Manzana':'Poblado rural'} · ${pl(D.p[i],'persona','personas')}</h3><p class="nota">${esc(cerca(i))}${j>=0?`. En el sector <b>${esc(S[j].n)}</b>`:''}<br>Parroquia ${esc(parr(i).n)}, ${parr(i).u?'urbana':'rural'}${D.fu.has(i)?`. <b>Ojo:</b> según el límite oficial está en el cantón ${esc(D.fu.get(i))}; el censo la cuenta aquí`:''}</p>${w.length?`<ul>${w.map(x=>`<li>${x}</li>`).join('')}</ul>`:'<p>El mapa no ve ladera ni quebrada cerca. Un técnico puede ver más.</p>'}${D.p[i]?`<p>${poc(D.k5[i],'menor','menores')} de 5 años, ${poc(D.m65[i],'mayor','mayores')} de 65, ${poc(D.an[i])} con mucha dificultad para caminar.</p>`:''}${e>=0?`<p><b>Encuentro:</b> ${esc(D.ref[e][0])}, a ${nf(D.dep[i])} m${D.ex[i]?' <b>(ojo: hay que cruzar una quebrada)</b>':''}.</p>`:''}<div class="fila"><a href="${gmap(D.px[i],D.py[i])}" target="_blank" rel="noopener">Ver en Google Maps</a></div>`;
  f.hidden=false;$('.x',f).onclick=()=>verManzana(-1);dibuja()}
