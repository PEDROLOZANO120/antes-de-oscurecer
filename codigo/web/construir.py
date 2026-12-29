# Una pagina, estilo, programa y datos en un solo archivo
# Uso: python construir.py salida.html     La version y la fecha salen de datos/version.json
import re,sys,json,os,hashlib,base64
W=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(W,'..','datos'); r=lambda p:open(p,encoding='utf8').read()
js='\n'.join(r(os.path.join(W,f)) for f in sorted(os.listdir(W)) if re.match(r'\d_.*\.js$',f)); css=r(os.path.join(W,'estilo.css'))
s=r(os.path.join(W,'pagina.html')); seg=lambda t:t.replace('</','<\\/'); V=json.loads(r(os.path.join(D,'version.json')))
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(); a,m,d=map(int,V['fecha'].split('-')); s=s.replace('__VER__',V['v']).replace('__FECHA__',f'{d} de {MES[m-1]} de {a}')
for k,v in{'CSS':css,'CAN':seg(r(os.path.join(D,'cantones.json'))),'CMAP':r(os.path.join(D,'cmap.json')),'PRU':seg(r(os.path.join(D,'prueba.json'))),'PAQ':r(os.path.join(D,'paquete2.json')),'LIM':r(os.path.join(D,'limites.json')),'JS':js.replace('</script','<\\/script')}.items(): s=s.replace(f'/*__{k}__*/',v,1)
# el sello: el navegador solo ejecuta los programas cuya huella esta en la cabecera. Quien cambie el programa tiene que volver a armar la pagina con esto
P=re.findall(r'<script>(.*?)</script>',s,re.S); assert len(P)==2 and s.count('__SELLOS__')==1
s=s.replace('__SELLOS__',' '.join("'sha256-"+base64.b64encode(hashlib.sha256(p.encode()).digest()).decode()+"'" for p in P))
out=sys.argv[1]; open(out,'w',encoding='utf8',newline='\n').write(s); print(out,'version',V['v'],round(os.path.getsize(out)/1e6,2),'MB')
