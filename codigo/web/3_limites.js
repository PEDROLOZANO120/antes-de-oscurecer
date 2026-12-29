// ================= Limites de provincia, canton y parroquia: una sola red de lineas para el mapa y las laminas
// Coordenadas en metros, UTM 17 Sur (al norte se le restan 10 000 000). Clases: 0 costa, 1 parroquia, 2 canton, 3 provincia, 4 pais; +10 si es entre vecinos
let LIM=null;
async function abreLim(){
  if(LIM)return LIM;const j=await infla(lee('lim')),junta=(q,b)=>[Math.min(q[0],b[0]),Math.min(q[1],b[1]),Math.max(q[2],b[2]),Math.max(q[3],b[3])],nada=[1e9,1e9,-1e9,-1e9];
  const A=j.a.map(v=>{const a=new Int32Array(v.length-1);let x=0,y=0,b=nada;for(let i=1;i<v.length;i+=2){x+=v[i];y+=v[i+1];a[i-1]=x;a[i]=y;b=junta(b,[x,y,x,y])}return{k:v[0],a,b}}),cj=R=>R.flat().reduce((q,r)=>junta(q,A[r<0?~r:r].b),nada);
  const P=j.p.map((p,i)=>({i,c:p[0],n:p[1],u:p[2],R:p[6],p:p[7],m:p[8],b:cj(p[6])})),C=j.c.map(q=>({c:q[0],n:q[1],pr:q[2],R:q[6],b:cj(q[6]),P:P.filter(p=>p.c===q[0])}));
  for(const q of C)q.L=new Set(q.P.flatMap(p=>p.R.flat().map(r=>r<0?~r:r)));
  return LIM={A,P,C,M:j.m,E:j.e,de:new Map(C.map(q=>[q.c,q]))}}
const cruza=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];
// f=[escala, dx, dy]: de metros a pantalla o a milimetros de papel
function traza(c,R,f){for(const r of R){let p=0;for(const q of r){const a=LIM.A[q<0?~q:q].a,n=a.length;for(let s=0;s<n;s+=2){const i=q<0?n-2-s:s,u=f[0]*a[i]+f[1],v=f[2]-f[0]*a[i+1];p?c.lineTo(u,v):c.moveTo(u,v);p=1}}c.closePath()}}
function dentro(R,x,y){let d=false;for(const r of R)for(const q of r){const a=LIM.A[q<0?~q:q].a;for(let i=2;i<a.length;i+=2){const s=a[i-1],t=a[i+1];if((s>y)!==(t>y)&&x<(a[i]-a[i-2])*(y-s)/(t-s)+a[i-2])d=!d}}return d}
const enB=(b,x,y)=>x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3];
function donde(x,y){const q=LIM.de.get(DAT.c),p=q.P.find(p=>enB(p.b,x,y)&&dentro(p.R,x,y));if(p)return'Parroquia '+p.n;const o=LIM.C.find(o=>o!==q&&enB(o.b,x,y)&&dentro(o.R,x,y));return o?o.c==='CO'?'Colombia':'Cantón '+o.n:''}
// las quebradas calculadas siguen un poco mar adentro: se cortan en la linea de costa
function secar(D){const T=500,cel=new Set(),b=LIM.de.get(D.c).b,vb=[b[0]-3e3,b[1]-3e3,b[2]+3e3,b[3]+3e3],cv=(x,y)=>Math.floor(x/T)*1e5+Math.floor(y/T),tierra=(x,y)=>LIM.C.some(o=>enB(o.b,x,y)&&dentro(o.R,x,y));
  for(const q of LIM.A)if(q.k%10===0&&cruza(q.b,vb))for(let i=2;i<q.a.length;i+=2){const x=q.a[i-2],y=q.a[i-1],dx=q.a[i]-x,dy=q.a[i+1]-y,n=Math.ceil(Math.hypot(dx,dy)/T)||1;for(let j=0;j<=n;j++)for(const u of[-T,0,T])for(const v of[-T,0,T])cel.add(cv(x+dx*j/n+u,y+dy*j/n+v))}
  if(!cel.size)return;const X=D.x0,Y=D.y0-1e7,S=[];
  for(const l of D.LN){const a=l.a,E=[];let e=true,hay=false;for(let i=0;i<a.length;i+=2){const x=a[i]+X,y=a[i+1]+Y;if(cel.has(cv(x,y)))e=tierra(x,y);E.push(e);hay||=!e}if(!hay){S.push(l);continue}
    let p=[];const corte=i=>{let t=[a[2*i],a[2*i+1]],m=[a[2*i+2],a[2*i+3]];if(!E[i])[t,m]=[m,t];for(let k=0;k<7;k++){const c=[(t[0]+m[0])/2,(t[1]+m[1])/2];if(tierra(c[0]+X,c[1]+Y))t=c;else m=c}return[Math.round(t[0]),Math.round(t[1])]};
    E.forEach((s,i)=>{if(s)p.push(a[2*i],a[2*i+1]);if(i+1<E.length&&E[i+1]!==s){p.push(...corte(i));if(s){if(p.length>2)S.push({k:l.k,a:Int32Array.from(p)});p=[]}}});if(p.length>2)S.push({k:l.k,a:Int32Array.from(p)})}
  D.LN=S}
// mejor sitio para cada nombre: se pinta cada zona con su propio color en una imagen chica y se busca el hueco mas ancho
const lr=document.createElement('canvas'),rx=lr.getContext('2d',{willReadFrequently:true}),tono=i=>`rgb(${i},${i*97%256},${i*57%256})`;
function sitios(w,h,paso,f,Z,tapa){
  const W=Math.ceil(w/paso),A=Math.ceil(h/paso);lr.width=W;lr.height=A;rx.setTransform(1/paso,0,0,1/paso,0,0);rx.fillStyle=tono(1);rx.fillRect(0,0,w,h);Z.forEach((z,i)=>{rx.beginPath();traza(rx,z.R,f);rx.fillStyle=tono(i+2);rx.fill('evenodd')});if(tapa)tapa();
  const d=rx.getImageData(0,0,W,A).data,N=W*A,id=new Int16Array(N),up=new Int16Array(N),dn=new Int16Array(N),B=new Map();for(let i=0;i<N;i++){const r=d[4*i];id[i]=r&&d[4*i+1]===r*97%256&&d[4*i+2]===r*57%256?r:-1}
  for(let i=W;i<N;i++)up[i]=id[i]===id[i-W]?up[i-W]+1:0;for(let i=N-W-1;i>=0;i--)dn[i]=id[i]===id[i+W]?dn[i+W]+1:0;
  for(let y=0;y<A;y++)for(let a=0,b;a<W;a=b){const r=id[y*W+a];b=a+1;while(b<W&&id[y*W+b]===r)b++;if(r<1)continue;const m=(a+b-1)>>1,v=Math.min(up[y*W+m],dn[y*W+m]),s=Math.min((b-a)/8,v);if(s>(B.get(r)?.s??0))B.set(r,{s,x:(m+.5)*paso,y:(y+.5)*paso,a:(b-a)/2*paso,v:v*paso})}
  return{mar:B.get(1),z:Z.map((_,i)=>B.get(i+2)),libre:(i,x0,y0,x1,y1)=>{for(let y=Math.floor(y0/paso);y<=y1/paso;y++)for(let x=Math.floor(x0/paso);x<=x1/paso;x++)if(x<0||y<0||x>=W||y>=A||id[y*W+x]!==i+2)return false;return true}}}
const TRA={1:[1.3,[6,4],0],2:[2.1,[11,4,2,4],7],3:[2.9,[16,4,2,4,2,4],11],4:[3.2,[9,5],11]};
// fondo: mar, resto del pais, cantones vecinos y el canton elegido
function pintaFondo(c,f,vb){const q=LIM.de.get(DAT.c);c.fillStyle=COLS.mar;c.fillRect(0,0,M.w,M.h);c.fillStyle=COLS.fuera;
  c.beginPath();for(const[p,L]of LIM.E)if(!/^(08|13)$/.test(p))for(const a of L)a.forEach(([x,y],i)=>{const u=f[0]*x*100+f[1],v=f[2]-f[0]*(y*100-1e7);i?c.lineTo(u,v):c.moveTo(u,v)});c.fill();
  c.beginPath();for(const o of LIM.C)if(o!==q&&cruza(o.b,vb))traza(c,o.R,f);c.fill('evenodd');c.beginPath();traza(c,q.R,f);c.fillStyle=COLS.mapa;c.fill('evenodd')}
function pintaLim(c,f,vb){const L=LIM.de.get(DAT.c).L;c.lineCap='butt';
  for(const k of[10,0,12,13,14,1,2,3,4]){const e=TRA[k%10],P=[new Path2D(),new Path2D()];let hay=0;LIM.A.forEach((q,j)=>{if(q.k!==k||!cruza(q.b,vb)||(k===1&&!L.has(j)))return;const a=q.a,p=P[L.has(j)?0:1];for(let i=0;i<a.length;i+=2){const u=f[0]*a[i]+f[1],v=f[2]-f[0]*a[i+1];i?p.lineTo(u,v):p.moveTo(u,v)}hay=1});if(!hay)continue;
    if(!e){c.strokeStyle=COLS.agua;c.lineWidth=1.2;P.forEach(p=>c.stroke(p));continue}
    c.strokeStyle=COLS.lim;if(e[2]){c.globalAlpha=.17;c.lineWidth=e[2];c.stroke(P[0]);c.globalAlpha=1}else{c.strokeStyle=COLS.mapa;c.globalAlpha=.7;c.lineWidth=e[0]+2.4;c.stroke(P[0]);c.globalAlpha=1;c.strokeStyle=COLS.lim}
    c.setLineDash(e[1]);c.lineWidth=e[0];c.stroke(P[0]);c.lineWidth=e[0]*.6;c.globalAlpha=.6;c.stroke(P[1]);c.globalAlpha=1;c.setLineDash([])}c.lineCap='round'}
// los nombres se acomodan cuando el mapa se queda quieto; mientras se mueve, siguen a su sitio
let RO=null,rl=0;
function nombresLim(f,vb){const cl=[DAT.c,M.cx,M.cy,M.k,M.w,M.h].join();
  if(!RO||RO.c!==DAT.c||(RO.cl!==cl&&!DE.size)){const q=LIM.de.get(DAT.c),Z=[...q.P,...LIM.C.filter(o=>o!==q&&cruza(o.b,vb))].slice(0,250),s=sitios(M.w,M.h,5,f,Z,()=>{rx.fillStyle='#000';rx.fillRect(0,0,120,92);rx.fillRect(M.w-66,0,66,170)}),g=(z,o)=>o&&z&&{...o,X:(z.x-f[1])/f[0],Y:(f[2]-z.y)/f[0],a:z.a,v:z.v};RO={cl,c:DAT.c,L:[...Z.map((z,i)=>g(s.z[i],{n:z.n,t:z.u==null?z.c==='CO'?3:2:1})),g(s.mar,{n:'Océano Pacífico',t:0})].filter(Boolean)}}
  else if(RO.cl!==cl){clearTimeout(rl);rl=setTimeout(dibuja,160)}
  return RO.L.map(o=>({...o,x:f[0]*o.X+f[1],y:f[2]-f[0]*o.Y}))}
const parr=i=>DAT.PQ[DAT.pa[i]],parrS=I=>{const t=new Map();for(const i of I)t.set(DAT.pa[i],(t.get(DAT.pa[i])||0)+DAT.p[i]+.1);const o=[...t].sort((a,b)=>b[1]-a[1]),s=o.reduce((a,b)=>a+b[1],0);return o.filter((x,j)=>!j||x[1]>s*.2).map(x=>DAT.PQ[x[0]].n).join(' y ')};
