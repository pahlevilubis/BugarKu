"""Ganti warna pakaian ke warna BugarKu, gabung normal+kilap, kecilkan, simpan WebP."""
import numpy as np, cv2, os
import os
SRC = os.environ.get('ROCKETBOX', 'rocketbox')   # folder berisi f/ dan m/ (lihat README.md)
def baca(p, alpha=False):
    from PIL import Image
    i=Image.open(p); return np.array(i.convert('RGBA' if alpha else 'RGB'))
def satval(a):
    mx=a.max(2).astype('f4'); mn=a.min(2).astype('f4'); return (mx-mn)/np.maximum(mx,1), mx/255
def lum(a): return (a[...,0]*.299+a[...,1]*.587+a[...,2]*.114).astype('f4')/255
def cat(img, topeng, warna, gamma=1.0, terang=1.0, lref=None):
    """warnai ulang memakai pola terang-gelap aslinya"""
    L=lum(img); m=topeng>0.5
    ref=lref if lref else float(np.median(L[m]))
    k=np.power(np.clip(L/ref,0.05,2.2),gamma)[...,None]*terang
    baru=np.clip(np.array(warna,'f4')[None,None]*k,0,255)
    t=cv2.GaussianBlur(topeng.astype('f4'),(0,0),1.0)[...,None]
    return np.clip(img*(1-t)+baru*t,0,255).astype('u1')
def kotak(shape,*r):
    m=np.zeros(shape[:2],bool); s=shape[0]/600
    for x0,y0,x1,y1 in r: m[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]=True
    return m
def simpan(a,nama,uk,q):
    a=cv2.resize(a,(uk,uk),interpolation=cv2.INTER_AREA)
    b=a[...,::-1] if a.shape[2]==3 else a[...,[2,1,0,3]]
    cv2.imwrite(nama,b,[cv2.IMWRITE_WEBP_QUALITY,q]); print(nama,os.path.getsize(nama)//1024,'KB')

os.makedirs('tex',exist_ok=True)
TOSKA=(24,158,148); NAVY=(38,46,66); ARANG=(44,50,64); PUTIH=(236,238,240)

# ── wanita ──
b=baca(f'{SRC}/f/f013_body_color.tga'); s,v=satval(b)
atasan=kotak(b.shape,(186,0,415,495)) & (s<0.13) & (v>0.12)
atasan=cv2.morphologyEx(atasan.astype('u1'),cv2.MORPH_CLOSE,np.ones((5,5)))
b=cat(b,atasan,TOSKA,1.0,1.0)
celana=kotak(b.shape,(0,300,194,600),(405,300,600,600)) & (v<0.45)
b=cat(b,celana,NAVY,0.85,1.15)
sepatu=kotak(b.shape,(80,95,190,190),(415,95,520,190)) & (s<0.12) & (v>0.25)
b=cat(b,sepatu,(232,236,238),0.9,1.0)
simpan(b,'tex/f_badan.webp',1024,88)
h=baca(f'{SRC}/f/f013_head_color.tga'); simpan(h,'tex/f_kepala.webp',1024,88)
o=baca(f'{SRC}/f/f013_opacity_color.tga',True); simpan(o,'tex/f_rambut.webp',1024,80)   # lalu diperkecil ke 512 di bawah

# ── pria ──
b=baca(f'{SRC}/m/m026_body_color.tga'); s,v=satval(b)
hsv=cv2.cvtColor(b,cv2.COLOR_RGB2HSV)
biru=kotak(b.shape,(190,20,410,510)) & (hsv[...,0]>95) & (hsv[...,0]<130) & (s>0.35)
# panel tengah lebih gelap
halusV=cv2.GaussianBlur(v,(0,0),6)
sisi=biru & (halusV>0.40); tengah=biru & ~sisi
b0=b.copy()
b=cat(b,tengah,ARANG,0.9,1.0); b=cat(b,sisi,TOSKA,0.9,1.0)
celana=kotak(b.shape,(0,0,184,116),(416,0,600,116)) & (s<0.15) & (v>0.35)
b=cat(b,celana,(50,56,70),0.8,1.0)
# garis merah sepatu -> oranye BugarKu
hs=cv2.cvtColor(b,cv2.COLOR_RGB2HSV)
merah=kotak(b.shape,(120,480,260,600),(340,480,490,600)) & ((hs[...,0]<8)|(hs[...,0]>172)) & (s>0.45) & (v>0.25)
b=cat(b,merah,(255,106,61),0.9,1.0)
simpan(b,'tex/m_badan.webp',1024,88)
h=baca(f'{SRC}/m/m026_head_color.tga'); simpan(h,'tex/m_kepala.webp',1024,88)

for d,k in (('f','f013'),('m','m026')):
    for bag in ('body','head'):
        n=baca(f'{SRC}/{d}/{k}_{bag}_normal.tga'); sp=baca(f'{SRC}/{d}/{k}_{bag}_specular.tga')
        a=n.copy(); a[...,2]=np.clip(lum(sp)*255,0,255).astype('u1')
        simpan(a,f'tex/{d}_{"badan" if bag=="body" else "kepala"}_n.webp',1024 if bag=='body' else 512,86)

# rambut512: perkecil ke 512, area tembus diberi warna rambut sekitar supaya tepinya bersih
from PIL import Image
o=np.array(Image.open('tex/f_rambut.webp').convert('RGBA')); a=o[...,3].astype('f4')/255; rgb=o[...,:3].astype('f4')
w=cv2.GaussianBlur(a,(0,0),12)+1e-4; isi=cv2.GaussianBlur(rgb*a[...,None],(0,0),12)/w[...,None]; rgb=rgb*a[...,None]+isi*(1-a[...,None])
k=cv2.resize(np.dstack([rgb,a*255]),(512,512),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1')
Image.fromarray(k,'RGBA').save('tex/f_rambut.webp',quality=82,alpha_quality=90,method=6)
