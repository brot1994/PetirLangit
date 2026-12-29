import sys
src,dst,app=sys.argv[1],sys.argv[2],sys.argv[3]=='app'
s=open(src).read()
fonts='''<style>
@font-face{font-family:'Black Ops One';src:url(fonts/black-ops-one-latin-400-normal.woff2) format('woff2');font-weight:400;font-display:swap}
@font-face{font-family:'Rubik';src:url(fonts/rubik-latin-500-normal.woff2) format('woff2');font-weight:500;font-display:swap}
@font-face{font-family:'Rubik';src:url(fonts/rubik-latin-700-normal.woff2) format('woff2');font-weight:700;font-display:swap}
@font-face{font-family:'Rubik';src:url(fonts/rubik-latin-800-normal.woff2) format('woff2');font-weight:800;font-display:swap}
</style>'''
a='<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=Black+Ops+One&family=Rubik:wght@500;700;800&display=swap" rel="stylesheet">'
assert a in s; s=s.replace(a,fonts)
b='<script src="https://cdn.jsdelivr.net/npm/three@0.159.0/build/three.min.js"></script>'
assert b in s; s=s.replace(b,'<script src="three.min.js"></script>')
if app:
    s=s.replace('      <button id="btnReset"','      <button id="btnApps" style="display:none">&#9664; Menu Utama (pilih game)</button>\n      <button id="btnReset"',1)
    s=s.replace("setTheme(themeOf(save.level));\n/* ---------- muat ---------- */","""setTheme(themeOf(save.level));
if(window.AndroidApp){try{AndroidApp.setOrientation('landscape');}catch(e){}$('btnApps').style.display='';$('btnApps').onclick=()=>{persist();try{AndroidApp.exit();}catch(e){}};}
/* ---------- muat ---------- */""",1)
open(dst,'w').write(s)
print('ok',len(s))

# --- inline images & fonts for Android WebView (file:// blocks WebGL textures from files) ---
if app:
    import base64,os,json,re
    d=os.path.dirname(src)
    s=open(dst).read()
    imgs={}
    for f in sorted(os.listdir(os.path.join(d,'img'))):
        if f.endswith('.webp'):
            imgs[f[:-5]]='data:image/webp;base64,'+base64.b64encode(open(os.path.join(d,'img',f),'rb').read()).decode()
    for f in os.listdir(os.path.join(os.path.dirname(dst),'fonts')):
        uri='data:font/woff2;base64,'+base64.b64encode(open(os.path.join(os.path.dirname(dst),'fonts',f),'rb').read()).decode()
        s=s.replace('url(fonts/'+f+')','url('+uri+')')
    a="loader.load('img/'+nm+'.webp',"
    assert a in s
    s=s.replace(a,"loader.load(window.IMGDATA[nm],")
    s=s.replace('<script src="three.min.js"></script>','<script src="three.min.js"></script>\n<script>window.IMGDATA='+json.dumps(imgs)+';</script>',1)
    md=os.path.join(os.path.dirname(src),'model')
    if os.path.isdir(md):
        ents=[]
        for f in sorted(os.listdir(md)):
            if f.endswith('.glb'):
                ents.append('"'+f[:-4]+'":"data:model/gltf-binary;base64,'+base64.b64encode(open(os.path.join(md,f),'rb').read()).decode()+'"')
        s=s.replace('<script src="three.min.js"></script>','<script src="three.min.js"></script>\n<script>window.MODELDATA={'+','.join(ents)+'};</script>',1)
    open(dst,'w').write(s)
    print('inlined',len(imgs),'images; size',len(s))
