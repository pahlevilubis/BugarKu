"""Render lembar contoh. python3 rn.py keluar.jpg kolom W H  model:id:t[:yaw[:pitch]] ..."""
import sys,base64,io,threading,http.server,functools,json,os
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
AKAR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'web')
if not os.path.exists(os.path.join(AKAR,'wanita.bin')):   # ambil hasil jadi dari aset app
    import shutil; shutil.copytree(os.path.join(AKAR,'..','..','..','app','src','main','assets','peraga'),AKAR,dirs_exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
class Perender:
    def __enter__(s):
        s.srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=AKAR)); threading.Thread(target=s.srv.serve_forever,daemon=True).start()
        s.p=sync_playwright().start(); s.b=s.p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]); s.pg=s.b.new_page()
        s.pg.on('console',lambda m:print('konsol:',m.text) if m.type in('error','warning') and 'ReadPixels' not in m.text else None); s.pg.on('pageerror',lambda e:print('ERROR',e))
        s.pg.goto(f'http://127.0.0.1:{s.srv.server_port}/uji.html'); s.ids=s.pg.evaluate('siap'); return s
    def __exit__(s,*a): s.b.close(); s.p.stop(); s.srv.shutdown()
    def __call__(s,**o): 
        d=s.pg.evaluate('o=>render(o)',o); return Image.open(io.BytesIO(base64.b64decode(d.split(',')[1])))
def lembar(s,spek,kolom,W,H,keluar,label=True,**umum):
    n=len(spek); br=(n+kolom-1)//kolom; o=Image.new('RGB',(kolom*W,br*H),'white')
    for i,q in enumerate(spek):
        im=s(w=W,h=H,**{**umum,**q}).convert('RGB')
        if label: ImageDraw.Draw(im).text((8,6),f"{q['id']} {q.get('t',q.get('pos',''))}",fill=(200,60,20))
        o.paste(im,((i%kolom)*W,(i//kolom)*H))
    o.save(keluar,quality=92); return o
if __name__=='__main__':
    keluar,kol,W,H_=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); sp=[]
    for a in sys.argv[5:]:
        q=a.split(':'); d=dict(model={'w':'wanita','p':'pria','n':'naya'}[q[0]],id=q[1],t=float(q[2]))
        if len(q)>3: d['yaw']=float(q[3])
        if len(q)>4: d['pitch']=float(q[4])
        sp.append(d)
    with Perender() as s: lembar(s,sp,kol,W,H_,keluar)
