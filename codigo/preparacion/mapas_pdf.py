# Imprime en un solo PDF los mapas A3 de una provincia: la provincia, cada canton y los poblados con gente en peligro mayor
# Uso: python mapas_pdf.py            Esmeraldas, en ../../mapas_esmeraldas.pdf
#      python mapas_pdf.py 13 salida.pdf      Manabi
import sys,os,re,time,pathlib,fitz
from playwright.sync_api import sync_playwright
PR=sys.argv[1] if len(sys.argv)>1 else '08'; R=pathlib.Path(__file__).resolve().parents[2]; SAL=sys.argv[2] if len(sys.argv)>2 else str(R/'mapas_esmeraldas.pdf'); U=os.environ.get('ADO') or next(R/n for n in('index.html','antes_de_oscurecer.html') if (R/n).exists()).as_uri(); t0=time.time(); H=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge'); g=b.new_context(viewport={'width':1360,'height':900},locale='es-EC',timezone_id='America/Guayaquil').new_page(); g.set_default_timeout(30000)
    g.route('**/*',lambda r:r.continue_() if r.request.url==U or r.request.url.startswith('file:') else r.abort()); g.goto(U); g.wait_for_function("()=>typeof DAT!=='undefined'&&DAT"); g.context.set_offline(True)      # no necesita la lluvia
    def hoja(t,niv): g.wait_for_selector('#hoja .lamina svg'); H.append((t,niv,g.pdf(prefer_css_page_size=True,print_background=True)))
    C=g.evaluate("p=>CAN.filter(c=>c.c.startsWith(p)).map(c=>[c.c,c.n,c.pr])",PR)
    for j,(k,n,pr) in enumerate(C):
        g.evaluate("async c=>{await elige(c)}",k); g.click('.tabs [data-t=papeles]')
        if not j: g.click('#doc-n [data-d=m_prov]'); hoja('Provincia de '+pr,1)
        g.click('#doc-n [data-d=m_canton]'); hoja('Cantón '+n,1); g.click('#doc-n [data-d=m_pob]')
        for i,t in g.evaluate("()=>poblados(DAT).map((o,i)=>[i,o.t,Math.round(o.p),Math.round(o.m)]).filter(o=>o[3]>=100&&o[2]>=800).sort((a,b)=>b[3]-a[3]).map(o=>o.slice(0,2))"): g.select_option('#lam-p',str(i)); g.wait_for_timeout(60); hoja(t,2)
    b.close()
d=fitz.open(); toc=[]
for i,(t,niv,f) in enumerate(H):
    q=fitz.open('pdf',f); assert len(q)==1,t; d.insert_pdf(q); toc.append([niv,t,i+1]); s=f'Mapa {i+1} de {len(H)}'; g=d[i]; g.insert_text((g.rect.width-31-fitz.get_text_length(s,'helv',8),g.rect.height-19),s,fontname='helv',fontsize=8,color=(.29,.35,.47))
d.set_toc(toc); d.set_metadata({'title':f'Provincia de {pr}. Mapas de peligro por laderas y quebradas, con límites de cantones y parroquias','author':'Proyecto Antes de oscurecer','subject':'Hojas A3'}); d.del_xml_metadata(); d=fitz.open('pdf',d.tobytes(garbage=4,deflate=True)); print(len(d),'hojas',round(time.time()-t0,1),'s')
# ---------- quita decimales sobrantes a las coordenadas: el archivo queda en la mitad y se ve igual
num=re.compile(rb'(?<![\w.<(/#])(-?\d*\.\d{3,})(?![\w.>)])')
def corto(m): v=float(m.group(1)); a=abs(v); s=b'%.*f'%(1 if a>=5000 else 2 if a>=100 else 3 if a>=10 else 4 if a>=1 else 8,v); return(s.rstrip(b'0').rstrip(b'.') or b'0') if b'.' in s else s
for x in range(1,d.xref_length()):
    if not d.xref_is_stream(x) or re.search(r'/Subtype\s*/Image|/Type\s*/(ObjStm|XRef)|/Length1|/FontFile',d.xref_object(x,compressed=True)): continue
    c=d.xref_stream(x)
    if c and re.search(rb'\b(re|[mlch])\s',c[:4000]): d.update_stream(x,b''.join(p if p[:1]==b'(' else num.sub(corto,p) for p in re.split(rb'(\((?:\\.|[^\\()])*\))',c)))
d.save(SAL,garbage=4,deflate=True,use_objstms=1,compression_effort=100); print(SAL,round(os.path.getsize(SAL)/1e6,2),'MB',round(time.time()-t0,1),'s')
