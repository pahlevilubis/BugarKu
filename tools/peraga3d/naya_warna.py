"""
Lukis tekstur Naya: kulit + celana ketat + kaus kaki (n_badan), atasan & celana olahraga (n_baju), muka (n_muka),
sepatu & aksesori (n_lain), rambut (n_rambut) -> web/tex/*.webp.   TEX=folder tekstur contoh CC0 (bawaan: naya_tex/)
"""
import numpy as np, cv2, os, cairocffi as ca, sys
from PIL import Image
import naya_bentuk as B
from naya_bentuk import *
from masker import raster, isi_tepi
TEX=os.environ.get('TEX',os.path.join(os.path.dirname(os.path.abspath(__file__)),'naya_tex')); OUT='web/tex'
NAVY=np.array([.155,.195,.345]); NAVY2=np.array([.115,.145,.265]); TOSKA=np.array([.10,.66,.56]); MINT=np.array([.60,.90,.80]); PUTIH=np.array([.965,.975,1.0]); HITAM=np.array([.10,.115,.19])
def baca(n): p=f'{TEX}/{n}.webp'; return np.asarray(Image.open(p if os.path.exists(p) else p[:-4]+'png').convert('RGBA')).astype('f4')/255
def tepi(d,w=.07): return np.clip(d/(2*w)+.5,0,1)          # 1 bila d>0, tepi halus selebar w cm
def cat(C,w,warna): C[...,:3]=C[...,:3]*(1-w[...,None])+np.asarray(warna)*w[...,None]
def simpan(im,n,q=90,alfa=False):
    a=np.clip(im*255+.5,0,255).astype('u1'); I=Image.fromarray(a if alfa else a[...,:3]); I.save(f'{OUT}/{n}.webp',quality=q,method=6,**({'alpha_quality':92,'exact':True} if alfa else {})); print(n,a.shape[:2],os.path.getsize(f'{OUT}/{n}.webp')//1024,'KB')
def kulit_warna(c):
    """kulit contoh -> kulit cerah hangat (dipakai sama untuk muka & badan supaya leher menyambung)"""
    c=c.copy(); c=np.clip(c*np.array([1.035,1.055,1.10]),0,1); dasar=np.array([1.0,.905,.845]); return np.clip(dasar+(c-dasar)*.80,0,1)
def bersih(im,isi,n):
    I=isi_tepi((np.clip(im,0,1)*255).astype('u1'),isi,r=10).astype('f4')/255; return I
N=1024
def posisi(P,Nn,U,T,n): A,isi=raster(P,Nn,np.zeros((len(P),1)),U,T,n); return A[...,:3],A[...,3:6],isi
def api(C,px,py,uk,warna):
    """lambang kecil: lidah api BugarKu. px,py koordinat cm terhadap pusat"""
    S=ca.ImageSurface(ca.FORMAT_A8,256,256); c=ca.Context(S); c.scale(256,256); c.move_to(.52,.04); c.curve_to(.60,.26,.86,.36,.84,.64); c.curve_to(.82,.88,.64,.97,.50,.97); c.curve_to(.34,.97,.16,.86,.16,.62); c.curve_to(.16,.46,.27,.38,.30,.25); c.curve_to(.36,.32,.38,.38,.39,.44); c.curve_to(.47,.34,.53,.20,.52,.04); c.close_path(); c.move_to(.50,.88); c.curve_to(.62,.88,.68,.80,.67,.70); c.curve_to(.66,.60,.55,.55,.53,.46); c.curve_to(.45,.56,.36,.62,.36,.74); c.curve_to(.36,.83,.42,.88,.50,.88); c.close_path(); c.set_fill_rule(ca.FILL_RULE_EVEN_ODD); c.fill()
    m=np.frombuffer(S.get_data(),'u1').reshape(256,S.get_stride())[:,:256]; w=cv2.remap(m,((px/uk+.5)*256).astype('f4'),((.5-py/uk)*256).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0).astype('f4')/255; cat(C,w,warna)
def badan():
    T=B_T; P,Nn,isi=posisi(B_P,B_N,B_U,T,N); s=baca('F00_002_02_Body_00'); s=cv2.resize(s,(N,N),interpolation=cv2.INTER_AREA); C=kulit_warna(s[...,:3]); x,y,z=P[...,0],P[...,1],P[...,2]; ay=np.abs(y)
    W=raster(B_P,B_N,np.c_[di_badan(B_P,B_W),B_W[:,[IDX['L Hand'],IDX['R Hand']]].sum(1)],B_U,T,N)[0][...,6:]; torso=W[...,0]
    # garis perut & tulang selangka tipis
    dpn=(Nn[...,0]>.3)&(torso>.6); g=np.exp(-(y/.42)**2)*halus(3.5,6.0,z)*(1-halus(zt(12.5),zt(15.5),z))*dpn; cat(C,g*.20,[.86,.62,.55])
    for zz in (zt(8.3),zt(11.6)): cat(C,np.exp(-((z-zz-.03*ay**1.5)/.34)**2)*(ay<4.2)*halus(.4,1.4,ay)*dpn*.10,[.86,.62,.55])
    cat(C,np.exp(-((ay-6.2+.10*(z-8))/.55)**2)*halus(2.5,5,z)*(1-halus(zt(11),zt(15),z))*dpn*.13,[.88,.66,.58])
    # celana ketat
    a=np.degrees(np.arctan2(ay-7.6*SK,x+.4)); q=z-KETAT; bw=(torso>.02)|(z<-2); m=tepi(q)*tepi(garis_pinggang(x)-.35-z)*(ay<22); cat(C,m,HITAM); cat(C,m*tepi(1.15-np.abs(q-1.6)*1.0-.72),TOSKA); cat(C,m*tepi(.16-np.abs(q-3.0)),TOSKA*.8)
    g=np.abs((a-92)+(z-KETAT)*4.2)-3.2; cat(C,m*tepi(-g*.13)*(q>3.4),TOSKA*.75)
    # bawah atasan
    j=raster(B_P,B_N,jarak_atasan(B_P)[:,None],B_U,T,N)[0][...,6]; cat(C,tepi(j-1.6,.2)*(torso>.3),NAVY2)
    # kaus kaki putih bergaris toska
    q=B.KAUS-z; m=tepi(q); cat(C,m,PUTIH); 
    for d in (2.6,4.3): cat(C,m*tepi(.46-np.abs(q-d)),TOSKA)
    cat(C,m*tepi(1.2-q)*(.5+.5*np.sin(np.degrees(np.arctan2(ay-5.0,x+2))*.42))*.13,[.62,.68,.80]); cat(C,m*np.exp(-((q-11.8)/1.6)**2)*(.5+.5*np.sin(z*3.1+x*.9))*.10,[.62,.68,.82])
    C[~isi]=0; simpan(bersih(C,isi,N),'n_badan',92); return
def baju():
    C=np.zeros((N,N,4),'f4'); tot=np.zeros((N,N),bool)
    # atasan (posisi asli badan supaya pola tidak melar)
    PS,US,_,T=atasan(); P0,Nn,isi=posisi(PS,normal_halus(PS,T),US,T,N); f=P0.reshape(-1,3); j=jarak_atasan(f).reshape(N,N); x,y,z=P0[...,0],P0[...,1],P0[...,2]; ay=np.abs(y); dp=x>.2
    A=np.zeros((N,N,4),'f4'); A[...,:3]=NAVY; tg=(z-KELIM_ATAS); bz=np.linspace(PS[:,2].min(),PS[:,2].max(),24); ir=[PS[np.abs(PS[:,2]-q)<1.6] for q in bz]; xa,xb,hw=[np.interp(z,bz,[f_(q) for q in ir]) for f_ in (lambda q:q[:,0].max(),lambda q:q[:,0].min(),lambda q:np.abs(q[:,1]).max())]
    xc=(xa+xb)/2; ph=np.degrees(np.arctan2(ay/hw,(x-xc)/((xa-xb)/2))); r=np.hypot(x-xc,ay); panel=np.minimum(np.minimum((ph-54)*r*.01745,(127-ph)*r*.01745),(zt(31.5)-z)); cat(A,tepi(panel),TOSKA); cat(A,tepi(.19-np.abs(panel)),PUTIH)
    dl=jarak_leher(y,z,x); da=garis_lengan(z,x)-ay
    cat(A,tepi(1.0-dl),TOSKA); cat(A,tepi(.13-np.abs(dl-1.12)),PUTIH); cat(A,tepi(.62-da),NAVY2); cat(A,tepi(2.3-tg),NAVY2); cat(A,tepi(.14-np.abs(tg-2.35)),TOSKA)
    for (y0,z0,mi,pj) in ((3.4,20.2,.35,3.2),(6.8,22.4,.55,2.6),(1.2,18.8,.08,2.2)): 
        d=np.abs((z-zt(z0))-mi*(ay-y0)); cat(A,np.exp(-(d/.20)**2)*np.exp(-((ay-y0)/pj)**4)*dp*.34,NAVY2*.8)
    api(A,np.where(dp,(y+4.6),99),z-zt(30.4),2.5,PUTIH); cat(A,tepi(.16-j)*.8,NAVY2*.7); A[...,3]=tepi(j,.40); C[isi]=A[isi]; tot|=isi
    # celana
    PS,US,_,T=celana(); P0,Nn,isi=posisi(PS,normal_halus(PS,T),US,T,N); f=P0.reshape(-1,3); j=jarak_celana(f).reshape(N,N); x,y,z=P0[...,0],P0[...,1],P0[...,2]; ay=np.abs(y); a=sudut_paha(f).reshape(N,N); A=np.zeros((N,N,4),'f4'); A[...,:3]=NAVY*1.10
    tb=garis_pinggang(x)-z; kl=(z-kelim_celana(a)); r=np.hypot(ay-7.6*SK,x+.4); lb=9+17*np.clip((tb-2.4)/16,0,1); sp=(lb-np.abs(a-92))*r*.01745; cat(A,tepi(sp)*tepi(tb-2.5),TOSKA); gm=np.abs(((z*1.0+(a-92)*.13)/2.1)%1-.5)*2.1; cat(A,tepi(sp)*tepi(tb-2.5)*tepi(.10-np.abs(gm-.5))*.55,MINT); cat(A,tepi(.17-np.abs(sp))*tepi(tb-2.5),PUTIH)
    cat(A,tepi(.62-kl*.93),PUTIH); cat(A,tepi(.13-kl*.93),[.55,.60,.72])
    cat(A,tepi(2.5-tb),NAVY2); cat(A,tepi(2.5-tb)*(.5+.5*np.sin(np.degrees(np.arctan2(y,x))*1.6))*.30,NAVY*1.35); cat(A,tepi(.10-np.abs(tb-2.5)),NAVY2*.7)
    for (y0,mi,pj) in ((4.2,.55,4.0),(9.5,-.8,3.5)):
        d=np.abs((z+6.5)-mi*(ay-y0)); cat(A,np.exp(-(d/.24)**2)*np.exp(-((ay-y0)/pj)**4)*(x>2)*.30,NAVY2)
    dpn=Nn[...,0]>.1   # tali
    for s in (1,-1): c=.45*s+s*.055*np.maximum(tb-1.2,0)**1.35; cat(A,tepi(.17-np.abs(y-c))*tepi(tb-1.1)*tepi(6.0+.6*s-tb)*dpn,PUTIH); cat(A,tepi(.21-np.abs(y-c))*tepi(tb-5.3-.6*s)*tepi(6.1+.6*s-tb)*dpn,TOSKA)
    for s in (1,-1): e=np.hypot((y-s*1.05)/1.05,(tb-1.35-.18*np.abs(y))/.52); cat(A,tepi((.20-np.abs(e-1)*.62))*dpn,PUTIH)
    A[...,3]=tepi(j,.40); C[isi]=A[isi]; tot|=isi
    o=bersih(C[...,:3],tot,N); al=isi_tepi((C[...,3:]*255).astype('u1'),tot,r=10).astype('f4')/255; simpan(np.dstack([o,al]),'n_baju',92,True)
def lain():
    S=ca.ImageSurface(ca.FORMAT_ARGB32,N,N); c=ca.Context(S); w=lambda q:c.set_source_rgb(*[float(np.clip(t,0,1)) for t in q]); K_=lambda x,y:(x*N,y*N)
    def pol(t,q): w(q); [c.line_to(*K_(*p)) for p in t]; c.close_path(); c.fill()
    def gar(t,q,l): w(q); c.set_line_width(l); c.set_line_cap(ca.LINE_CAP_ROUND); c.set_line_join(ca.LINE_JOIN_ROUND); [c.line_to(*K_(*p)) for p in t]; c.stroke()
    w(PUTIH); c.paint(); V=lambda s,q:(s,q*.5)
    ab=np.array([.80,.85,.90])
    for sx in np.arange(.70,.86,.008):          # kain jaring di depan
        for q in np.arange(.06,.95,.020): w(ab); c.arc(*K_(*V(sx+.004*(int(q/.02)%2),q)),1.5,0,6.3); c.fill()
    pol([V(.875,0)]+[V(.875+.03*np.sin(np.pi*t),t) for t in np.linspace(0,1,20)]+[V(1,1),V(1,0)],[.90,.94,.97]); gar([V(.875+.03*np.sin(np.pi*t),t) for t in np.linspace(0,1,20)],[.62,.68,.78],3)
    pol([V(0,0),V(.15,0),V(.10,.30),V(.08,.5),V(.10,.70),V(.15,1),V(0,1)],TOSKA); gar([V(.15,0),V(.10,.30),V(.08,.5),V(.10,.70),V(.15,1)],NAVY,3.5)
    for m in (0,1):
        f=(lambda q:q) if m==0 else (lambda q:1-q)
        pol([V(.30,f(0)),V(.37,f(0)),V(.47,f(.33)),V(.43,f(.33))],TOSKA); pol([V(.41,f(0)),V(.46,f(0)),V(.53,f(.30)),V(.505,f(.31))],NAVY); pol([V(.60,f(0)),V(.70,f(0)),V(.66,f(.12)),V(.60,f(.10))],MINT); gar([V(.60,f(0)),V(.60,f(.10)),V(.66,f(.12)),V(.70,f(0))],[.62,.68,.78],2.5)
    td=[V(.37,.36),V(.72,.40),V(.755,.5),V(.72,.60),V(.37,.64)]; pol(td,MINT*.95+.04); gar(td+[td[0]],NAVY,3.5)
    for i,sx in enumerate(np.linspace(.42,.69,5)): gar([V(sx-.012,.325),V(sx+.012,.675)],[.55,.61,.72],17); gar([V(sx-.012,.325),V(sx+.012,.675)],PUTIH,12.5); [ (w(NAVY),c.arc(*K_(*V(sx+(-.014 if q<.5 else .014),q)),3.4,0,6.3),c.fill()) for q in (.31,.69)]
    gar([V(.40,.44),V(.33,.36),V(.36,.47),V(.40,.5),V(.36,.53),V(.33,.64),V(.40,.56)],PUTIH,8)
    for q in (0,1): gar([V(0,q),V(1,q)],[.55,.61,.72],5)
    # dinding sol
    pol([(0,.5),(1,.5),(1,.62),(0,.62)],PUTIH); pol([(0,.5),(1,.5),(1,.533),(0,.533)],TOSKA); gar([(0,.5345),(1,.5345)],[.45,.52,.62],2.5); gar([(0,.583),(1,.583)],[.72,.78,.86],3)
    for u in np.arange(.02,1,.035): gar([(u,.548),(u+.012,.572)],MINT*.9,5)
    pol([(0,.62),(1,.62),(1,.80),(0,.80)],TOSKA*.92); 
    for u in np.arange(0,1.05,.045): gar([(u,.62),(u-.04,.71),(u,.80)],PUTIH*.95,6)
    pol([(0,.80),(1,.80),(1,1),(0,1)],PUTIH); pol([(0,.80),(.13,.80),(.13,.86),(0,.86)],MINT*.55+PUTIH*.45); pol([(.13,.80),(.27,.80),(.27,.885),(.13,.885)],TOSKA); [gar([(.14+.0125*i,.80),(.14+.0125*i,.885)],TOSKA*.80,3) for i in range(9)]; pol([(.27,.87),(.36,.87),(.36,.93),(.27,.93)],MINT)
    # gelang (.40-.60, .82-.90), tali jam (.62-.80), muka jam (.82-.98 x .82-.98)
    pol([(.39,.81),(.61,.81),(.61,.91),(.39,.91)],TOSKA); pol([(.39,.849),(.61,.849),(.61,.871),(.39,.871)],PUTIH); [gar([(.40+.008*i,.81),(.40+.008*i,.91)],TOSKA*.90,1.2) for i in range(26)]
    pol([(.62,.81),(.81,.81),(.81,.91),(.62,.91)],TOSKA*.92); [ (w(NAVY2),c.arc(*K_(.63+.012*i,.86),2.6,0,6.3),c.fill()) for i in range(15)]
    pol([(.82,.81),(1,.81),(1,1),(.82,1)],[.16,.18,.25]); pol([(.838,.838),(.972,.838),(.972,.972),(.838,.972)],[.06,.08,.13]); c.set_line_width(7)
    for r_,q,a1 in ((.052,TOSKA*1.15,5.0),(.040,[1.0,.45,.25],3.9),(.028,[.98,.80,.30],4.5)): w(q); c.arc(*K_(.905,.905),r_*N,-1.57,-1.57+a1); c.stroke()
    im=np.frombuffer(S.get_data(),'u1').reshape(N,N,4)[...,[2,1,0]].astype('f4')/255; simpan(im,'n_lain',90)
def iris(n=640):
    """satu iris toska (RGBA n x n): pupil gelap, atas gelap, bawah terang, pantulan halus"""
    y,x=np.mgrid[0:n,0:n].astype('f4'); u=(x+.5)/n*2-1; v=(y+.5)/n*2-1; r=np.hypot(u,v); a=np.arctan2(v,u); C=np.zeros((n,n,4),'f4'); g=halus(-.9,.95,v)
    C[...,:3]=np.array([.015,.20,.22])*(1-g)[...,None]+np.array([.30,.90,.74])*g[...,None]; C[...,:3]=C[...,:3]*(1-.28*np.exp(-((r-.62)/.10)**2)[...,None]*(1-g[...,None]))
    s=.5+.5*np.sin(a*34+np.sin(a*7)*1.4); cat(C,s*halus(.36,.55,r)*(1-halus(.78,.92,r))*.20,[.72,1.0,.90]); cat(C,np.exp(-((np.hypot(u,(v-.50)*1.25)-.02)/.36)**2)*.72,[.70,1.0,.86]); cat(C,np.exp(-((u-.0)/.40)**2-((v-.74)/.10)**2)*.7,[.93,1.0,.94])
    cat(C,1-halus(.30,.37,r),[.01,.095,.13]); cat(C,np.exp(-((r-.34)/.05)**2)*(v>0)*.45,[.25,.75,.68]); cat(C,halus(.84,.93,r),[.01,.12,.16]); cat(C,halus(.12,-.92,v)*0+(1-halus(-.92,-.28,v))*.72*(r<1),[.01,.09,.13])
    for (cx,cy,rx,ry,ro,k_) in ((-.34,-.40,.25,.19,-.5,1.0),(.36,.34,.11,.09,0,.95),(-.10,.62,.06,.05,0,.8)):
        dx,dy=u-cx,v-cy; p=(dx*np.cos(ro)+dy*np.sin(ro))/rx; q=(-dx*np.sin(ro)+dy*np.cos(ro))/ry; cat(C,(1-halus(.86,1.04,np.hypot(p,q)))*k_,[1,1,1])
    C[...,3]=1-halus(.965,1.0,r); return C
def muka():
    C=np.zeros((N,N,4),'f4'); C[...,3]=1
    def tempel(im,nm,uk=None):
        a=ATLAS[nm]; x0,x1,y0,y1=[int(q*N) for q in a]; C[y0:y1,x0:x1]=cv2.resize(im,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    f=baca('F00_000_00_Face_00'); f[...,:3]=kulit_warna(f[...,:3]); f[...,3]=1; n=f.shape[0]; Y,X=np.mgrid[0:n,0:n]/n
    for s in (-1,1):
        cat(f,np.exp(-((X-.5-s*.185)/.062)**2-((Y-.652)/.030)**2)*.34,[1.0,.56,.52])
        for i in range(3): d=np.abs((X-.5-s*.185-(i-1)*.021)+(Y-.655)*.45*1); cat(f,np.exp(-(d/.0022)**2)*(np.abs(Y-.655)<.013)*.38,[.95,.42,.42])
    cat(f,np.exp(-((X-.5)/.040)**2-((Y-.772)/.009)**2)*.34,[.97,.52,.50]); tempel(f,'kulit')
    U=D['muka_U'][np.unique(D['muka_t5'])]; ir=np.zeros((512,1024,4),'f4'); I=iris()
    for s in (0,1):
        q=U[(U[:,0]>.5)==bool(s)]; lo,hi=q.min(0),q.max(0); x0,x1=int(lo[0]*1024)-2,int(hi[0]*1024)+3; y0,y1=int(lo[1]*512)-2,int(hi[1]*512)+3; J=cv2.resize(I,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); al=J[...,3:]; ir[y0:y1,x0:x1,:3]=J[...,:3]; ir[y0:y1,x0:x1,3:]=al
    ir[ir[...,3]==0,:3]=[.02,.12,.16]; tempel(ir,'iris')
    w=baca('F00_000_00_EyeWhite_00'); g=w[...,:3].mean(-1,keepdims=True); g=(g-g.min())/(g.max()-g.min()); w[...,:3]=np.array([.70,.72,.83])*(1-g)+np.array([.985,.985,1.0])*g; w[...,3]=1; tempel(w,'putih')
    for nm,fl,gl,tr in (('garis','F00_000_00_FaceEyeline_00',[.13,.115,.18],[.34,.30,.40]),('bulu','F00_000_00_FaceEyelash_00',[.13,.115,.18],[.40,.37,.48]),('alis','F00_000_00_FaceBrow_00',[.44,.45,.54],[.60,.61,.70])):
        q=baca(fl); l=q[...,:3].mean(-1,keepdims=True); 
        if nm!='alis': q[...,3]*=1-.62*halus(.45,.95,l[...,0])
        else: q[...,3]=np.clip(q[...,3]*1.5,0,1)
        q[...,:3]=np.array(gl)*(1-l)+np.array(tr)*l; tempel(q,nm)
    q=baca('F00_000_00_FaceMouth_00'); tempel(q,'mulut'); h=np.zeros((512,1024,4),'f4'); h[...,:3]=1; tempel(h,'kilau'); simpan(C,'n_muka',93,True)
def rambut():
    n=512; rng=np.random.default_rng(3); v=np.linspace(0,1,n)[:,None]; dasar=np.array([.905,.915,.955]); C=np.zeros((n,n,3),'f4')+dasar
    def garis(m,kr,lb):
        s=np.zeros(n)
        for _ in range(m): x=rng.integers(0,n); L=rng.uniform(*lb); s+=rng.uniform(-1,1)*np.exp(-(((np.arange(n)-x+n/2)%n-n/2)/L)**2)
        return s/np.abs(s).max()*kr
    halus_=garis(150,1,(1.2,3.5)); kasar=garis(26,1,(6,16)); e=np.exp(-((v-.5)/.42)**4)
    for i in range(3): C[...,i]+= (.050*halus_+.045*kasar)[None]*(.35+.65*e)*(1 if i<2 else .7)
    gl=np.clip(-halus_*.6-kasar*.7,0,1)[None]*(.4+.6*e); C=C*(1-.16*gl[...,None])+np.array([.66,.68,.82])*.16*gl[...,None]; ak=halus(.35,0,v)*0+(1-halus(0,.16,v)); C=C*(1-.20*ak[...,None])+np.array([.62,.64,.78])*.20*ak[...,None]; uj=halus(.72,1.0,v); C=C*(1-.22*uj[...,None])+np.array([.72,.88,.90])*.22*uj[...,None]
    simpan(np.clip(C,0,1),'n_rambut',92)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); w=sys.argv[1:] or ['badan','baju','lain','muka','rambut']; [globals()[q]() for q in w]
