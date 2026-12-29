# Arma el visor: version web (un archivo por canton) y copia de un solo archivo que abre sin internet
import re,os,sys,json,hashlib,base64,shutil,glob
A=os.path.dirname(os.path.abspath(__file__)); V='1.0'; S=A+'/'; O=os.path.abspath(A+'/../../../visor'); r=lambda p:open(p,encoding='utf8').read(); js='\n'.join(r(f) for f in sorted(glob.glob(S+'[0-9]_*.js'))); css=r(S+'estilo.css')
HU=hashlib.sha256(b''.join(open(f,'rb').read() for f in sorted(glob.glob(O+'/datos/*.gz')+glob.glob(O+'/som/*.webp')))).hexdigest()[:10]     # si cambian los datos, cambia la direccion de cada archivo
def pagina(datos,web):
    s=r(S+'pagina.html').replace('__VER__',V).replace('__DAT__',HU).replace('/*__CSS__*/',css).replace('<!--__DATOS__-->',datos).replace('/*__JS__*/',js.replace('</script','<\\/script'),1)
    P=re.findall(r'<script>(.*?)</script>',s,re.S); assert len(P)==2,len(P); h=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(p.encode()).digest()).decode()+"'" for p in P); s=s.replace('__SELLOS__',h)
    if not web: s=s.replace("connect-src 'self' https","connect-src https").replace("worker-src 'self'; ",'')
    return s
o=O; open(o+'/index.html','w',encoding='utf8',newline='\n').write(pagina('',1)); E={}
for f in sorted(glob.glob(O+'/datos/*.gz')): n=os.path.basename(f); E[n]=base64.b64encode(open(f,'rb').read()).decode()
for f in sorted(glob.glob(O+'/som/*.webp')): n=os.path.basename(f); E[n]=base64.b64encode(open(f,'rb').read()).decode()
shutil.copyfile(S+'sw.js',o+'/sw.js')
u=o+'/visor_manabi_esmeraldas.html'; open(u,'w',encoding='utf8',newline='\n').write(pagina('<script type="application/json" id="datos">'+json.dumps(E)+'</script>',0)); print('web',round(os.path.getsize(o+'/index.html')/1e3),'KB; un archivo',round(os.path.getsize(u)/1e6,2),'MB')
