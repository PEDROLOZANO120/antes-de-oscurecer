# Une pagina, estilo, programa y datos en un solo archivo
import re,sys,json,os
W=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(W,'..','datos'); r=lambda p:open(p,encoding='utf8').read()
js='\n'.join(r(os.path.join(W,f)) for f in sorted(os.listdir(W)) if re.match(r'\d_.*\.js$',f)); css=r(os.path.join(W,'estilo.css'))
s=r(os.path.join(W,'pagina.html')); seg=lambda t:t.replace('</','<\\/')
for k,v in{'CSS':css,'CAN':seg(r(os.path.join(D,'cantones.json'))),'CMAP':r(os.path.join(D,'cmap.json')),'PRU':seg(r(os.path.join(D,'prueba.json'))),'PAQ':r(os.path.join(D,'paquete2.json')),'LIM':r(os.path.join(D,'limites.json')),'JS':js.replace('</script','<\\/script')}.items(): s=s.replace(f'/*__{k}__*/',v,1)
out=sys.argv[1]; open(out,'w',encoding='utf8',newline='\n').write(s); print(out,round(os.path.getsize(out)/1e6,2),'MB')
