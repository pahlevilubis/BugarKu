"""Peta otot di ruang tekstur: R = id1*16+id2, G = bobot1, B = bobot2 -> web/tex/{f,m}_{badan,kepala}_o.webp (lossless)."""
import numpy as np, cv2
from PIL import Image
from olah_mesh import IDX, halus
from otot import OTOT, OID
rad=np.radians
def raster(P,N,W,uv,tri,n):
    """isi tiap teksel dengan posisi, normal, bobot tulang hasil interpolasi"""
    nk=W.shape[1]; out=np.zeros((n,n,6+nk),'f4'); isi=np.zeros((n,n),bool); A=np.c_[P,N,W].astype('f4')
    for t in tri:
        p=uv[t]*n-0.5; lo=np.maximum(np.floor(p.min(0)).astype(int),0); hi=np.minimum(np.ceil(p.max(0)).astype(int)+1,n)
        if (hi<=lo).any(): continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); a,b,c=p; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0=1-w1-w2; m=(w0>=-.02)&(w1>=-.02)&(w2>=-.02)
        if not m.any(): continue
        v=w0[m][:,None]*A[t[0]]+w1[m][:,None]*A[t[1]]+w2[m][:,None]*A[t[2]]; out[Y[m],X[m]]=v; isi[Y[m],X[m]]=True
    return out,isi
def lengkung(p,n=14):
    """Catmull-Rom tertutup"""
    p=np.array(p,float); o=[]
    for i in range(len(p)):
        a,b,c,d=p[i-1],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o)
def poli(px,py,titik,lunak,skala=(1,1),bulat=True):
    """1 di dalam poligon halus. px,py koordinat; titik dalam satuan sama; lunak = lebar tepi (satuan x skala)"""
    q=lengkung(titik) if bulat else np.array(titik,float); s=np.array(skala,float); q=q*s; lo=q.min(0)-3*lunak; hi=q.max(0)+3*lunak; res=lunak/3.0; W,H=np.ceil((hi-lo)/res).astype(int)+1
    im=np.zeros((H,W),'u1'); cv2.fillPoly(im,[np.round((q-lo)/res*16).astype(np.int32)],255,cv2.LINE_AA,4); im=cv2.GaussianBlur(im,(0,0),3.0*.55)
    mx=((px*s[0]-lo[0])/res).astype('f4'); my=((py*s[1]-lo[1])/res).astype('f4'); return cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0).astype('f4')/255
def gelendong(a,t,pus,lebar,t0,t1,condong=0.0,pangkat=.6,puncak=.5,lunak=5.0):
    """bentuk kumparan di sekeliling tungkai: a sudut (derajat), t 0..1 sepanjang tulang"""
    s=np.clip((t-t0)/(t1-t0),0,1); e=np.log(.5)/np.log(puncak); f=np.sin(np.pi*s**e)**pangkat; d=np.abs((a-pus-condong*(s-.5)+180)%360-180); return (1-halus(-lunak,lunak,d-lebar*f))*(f>0.02)
def serat(fase,kuat=.16): return 1-kuat*(0.5-0.5*np.cos(fase))**3
def bentuk(nama,A):
    """A: [...,pos3,nor3,W] -> S [...,16]"""
    d=np.load(f'{nama}.npz'); K=d['kepala']; k=lambda t:K[IDX[t]]; P,N=A[...,:3],A[...,3:6]; W=A[...,6:]; bb=lambda *q:W[...,[IDX[i] for i in q]].sum(-1)
    x,y,z=P[...,0],P[...,1],P[...,2]; nx,ny,nz=N[...,0],N[...,1],N[...,2]; ay=np.abs(y); S=np.zeros(P.shape[:-1]+(16,),'f4')
    by=abs(k('L UpperArm')[1]); zS=k('L UpperArm')[2]; u=ay/by; h=z/zS; sk=(by,zS); up=d['pos']; bw=d['W']
    batang=bw[:,[IDX[i] for i in('Pelvis','Spine','Spine1','Spine2','L Clavicle','R Clavicle','Neck')]].sum(1)>.7
    zz=np.linspace(-16,zS*1.32,28); tg=[]; 
    for q in zz: m=batang&(np.abs(up[:,2]-q)<3.5)&(np.abs(up[:,1])<by*.8); tg.append((up[m][:,0].min()+up[m][:,0].max())/2 if m.sum()>3 else (tg[-1] if tg else 0))
    xt=x-np.interp(z,zz,tg); th=np.degrees(np.arctan2(ay,xt)); depan=halus(-.12,.20,nx); belakang=1-halus(-.20,.12,nx)
    kep=bb('Head'); bad=bb('Pelvis','Spine','Spine1','Spine2','L Clavicle','R Clavicle','Neck'); lg=bb('L UpperArmA','L UpperArm','R UpperArmA','R UpperArm'); pahaw=bb('L ThighA','L Thigh','R ThighA','R Thigh'); B=np.clip(bad+lg,0,1)*(1-kep*.7); def_=lambda n:OID[n]
    j=lambda *t:t
    # dada
    pk=poli(u,h,[(.045,.97),(.22,1.02),(.50,1.035),(.80,.985),(1.03,.87),(1.02,.77),(.86,.66),(.60,.590),(.30,.585),(.055,.655)],.9,sk)
    fs=np.degrees(np.arctan2(h*zS-.86*zS,(1.10-u)*by)); S[...,OID['dada']]=pk*depan*B*serat(rad(fs)*26)
    # perut (6 kotak) + bagian bawah
    pr=0
    for a,b,l0,l1 in ((.470,.572,.36,.37),(.345,.452,.365,.36),(.218,.327,.36,.35)): pr=np.maximum(pr,poli(u,h,[(.035,a+.012),(.09,a),(.27,a),(l1,a+.02),(l0,b-.02),(.27,b),(.09,b),(.035,b-.012)],.55,sk))
    pr=np.maximum(pr,poli(u,h,[(.035,.185),(.09,.200),(.27,.200),(.35,.180),(.32,.04),(.22,-.10),(.09,-.17),(.035,-.16)],.55,sk)); S[...,OID['perut']]=pr*depan*np.clip(bad+pahaw,0,1)*serat(u*by*5.2,.10)
    # samping perut
    ob=poli(th,h,[(26,.52),(48,.60),(74,.635),(98,.58),(112,.44),(114,.16),(96,.02),(66,-.03),(36,.03),(22,.16)],1.0,(.22,zS))*halus(.395,.445,u); S[...,OID['oblik']]=ob*bad*serat((h*zS*.9+th*.13)*2.5,.14)*(1-belakang*halus(100,118,th))
    # punggung atas: trapesius, latisimus, belikat
    tr=poli(u,h,[(.0,1.36),(.17,1.30),(.31,1.16),(.62,1.085),(.90,1.04),(.84,.955),(.52,.905),(.29,.79),(.11,.60),(.0,.50)],.8,sk)*serat(np.degrees(np.arctan2(h*zS-1.02*zS,(1.0-u)*by))*.42)
    la=poli(u,h,[(.065,.475),(.17,.62),(.32,.725),(.60,.745),(.86,.800),(1.04,.820),(1.04,.66),(.94,.48),(.76,.30),(.54,.155),(.40,.165),(.21,.355)],.8,sk)*serat(np.degrees(np.arctan2(h*zS-.92*zS,(1.12-u)*by))*.42)
    be=poli(u,h,[(.36,.795),(.56,.880),(.82,.925),(.99,.905),(.96,.845),(.66,.785),(.42,.755)],.7,sk); S[...,OID['punggung_atas']]=np.maximum(np.maximum(tr,la),be)*belakang*np.clip(bad+lg+kep*halus(1.36,1.22,h),0,1)
    # punggung bawah
    pb=poli(u,h,[(.035,-.08),(.030,.18),(.030,.43),(.10,.425),(.25,.29),(.40,.14),(.41,.0),(.28,-.09)],.7,sk); S[...,OID['punggung_bawah']]=pb*belakang*np.clip(bad+pahaw,0,1)*serat(u*by*5.0,.14)
    # bokong
    L3=np.linalg.norm(k('L Calf')-k('L Thigh')); lb={'f':16.8,'m':17.4,'n':16.4}[nama]; bo=poli(ay/lb,z/L3,[(.05,.03),(.22,.155),(.55,.195),(.88,.12),(1.02,-.05),(.95,-.22),(.70,-.345),(.38,-.365),(.11,-.29),(.045,-.13)],.9,(lb,L3)); S[...,OID['bokong']]=bo*(1-halus(-.05,.35,nx))*np.clip(bad+pahaw,0,1)*serat((ay*.75-z*.62)*1.9,.14)
    # leher & pundak
    nk=np.clip(bb('Neck')+kep+bb('L Clavicle','R Clavicle'),0,1); zN=1.0; tn=np.degrees(np.arctan2(ay,x-(k('Neck')[0]*.5+k('Head')[0]*.5)-1.5))
    zl=k('Neck')[2]; tl=k('Head')[2]-zl; v=(z-zl)/tl; sc=poli(tn,v,[(12,-.50),(24,-.58),(52,.0),(78,.62),(102,1.08),(90,1.22),(58,.86),(30,.22)],.8,(.13,tl)); tp=poli(u,h,[(.0,1.36),(.17,1.31),(.31,1.17),(.58,1.10),(.80,1.06),(.76,1.0),(.48,.985),(.18,1.04),(.0,1.06)],.8,sk)*halus(74,100,tn)*(1-halus(-.1,.35,nx))
    S[...,OID['leher']]=np.maximum(sc,tp)*nk*(ay<by*1.05)
    for s_,t_ in (('L',1),('R',-1)):
        sisi=(y*t_>0)
        a,b,c=k(f'{s_} UpperArm'),k(f'{s_} Forearm'),k(f'{s_} Hand'); la_=np.linalg.norm(b-a); U=(b-a)/la_; F=(c-b)/np.linalg.norm(c-b); tk=F-U*(F@U); tk/=np.linalg.norm(tk); lr=np.array([0,t_,1.0]); lr-=U*(lr@U); lr/=np.linalg.norm(lr)
        r=P-a; t=(r@U)/la_; q=r-(r@U)[...,None]*U; dl=np.degrees(np.arctan2(q[...,0],q@lr)); w=bb(f'{s_} UpperArmA',f'{s_} UpperArm'); ws=np.clip(w+bb(f'{s_} Clavicle')+bb('Spine2')*halus(.80,.95,u),0,1)*sisi
        # bahu: tiga kepala deltoid
        de=0
        for pt in ([(-30,-.30),(30,-.30),(33,.05),(24,.34),(0,.56),(-24,.34),(-33,.05)],[(38,-.27),(75,-.20),(112,-.02),(100,.16),(62,.34),(16,.55),(30,.32),(38,.05)],[(-38,-.27),(-75,-.20),(-112,-.02),(-100,.16),(-62,.34),(-16,.55),(-30,.32),(-38,.05)]): de=np.maximum(de,poli(dl,t,pt,.75,(.10,la_)))
        S[...,OID['bahu']]=np.maximum(S[...,OID['bahu']],de*ws*serat(dl*.20,.12))
        lp=np.cross(U,tk); al=np.degrees(np.arctan2(q@lp,q@tk))
        S[...,OID['bisep']]=np.maximum(S[...,OID['bisep']],gelendong(al,t,0,56,.26,1.0,pangkat=.62)*w*serat(al*.16,.14))
        ts=np.maximum(gelendong(al,t,147,31,.18,.86,puncak=.42),gelendong(al,t,-147,31,.18,.90,puncak=.46)); S[...,OID['trisep']]=np.maximum(S[...,OID['trisep']],ts*w*serat(al*.20,.14))
        rf=P-b; lf=np.linalg.norm(c-b); tf=(rf@F)/lf; qf=rf-(rf@F)[...,None]*F; e1=U-F*(U@F); e1/=-np.linalg.norm(e1); e2=np.cross(F,e1); af=np.degrees(np.arctan2(qf@e2,qf@e1)); wf=bb(f'{s_} Forearm',f'{s_} ForearmT')
        S[...,OID['lengan_bawah']]=np.maximum(S[...,OID['lengan_bawah']],np.maximum(gelendong(af,tf,0,80,-.02,.84,puncak=.32),gelendong(af,tf,180,80,-.02,.84,puncak=.32))*wf*serat(af*.15,.14))
        a,b,c=k(f'{s_} Thigh'),k(f'{s_} Calf'),k(f'{s_} Foot'); U=(b-a)/L3; r=P-a; t=(r@U)/L3; q=r-(r@U)[...,None]*U; pj=np.array([-.4 if nama=='f' else .6,0,0]); q=q-pj; al=np.degrees(np.arctan2(q[...,1]*t_,q[...,0])); w=bb(f'{s_} ThighA',f'{s_} Thigh')+bb('Pelvis')*halus(-.02,-.14,z/L3)*sisi; w=np.clip(w,0,1)
        qd=np.maximum(np.maximum(gelendong(al,t,3,23,.03,.90,condong=-6),gelendong(al,t,55,25,.10,.93,condong=-16,puncak=.55)),gelendong(al,t,-41,18,.42,1.0,condong=10,puncak=.66)); S[...,OID['paha_depan']]=np.maximum(S[...,OID['paha_depan']],qd*w*serat(al*.30+t*9,.14))
        S[...,OID['paha_dalam']]=np.maximum(S[...,OID['paha_dalam']],gelendong(al,t,-84,33,-.10,.66,condong=24,puncak=.36)*w*serat(al*.20-t*10,.14))
        hm=np.maximum(gelendong(al,t,150,25,.20,1.02,condong=-12,puncak=.48),gelendong(al,t,-152,25,.20,1.02,condong=12,puncak=.48)); S[...,OID['paha_belakang']]=np.maximum(S[...,OID['paha_belakang']],hm*np.clip(w+bb(f'{s_} Calf')*.8,0,1)*serat(al*.22,.14))
        L4=np.linalg.norm(c-b); U=(c-b)/L4; r=P-b; t=(r@U)/L4; q=r-(r@U)[...,None]*U; al=np.degrees(np.arctan2(q[...,1]*t_,q[...,0]+(1.0 if nama=='f' else 1.5))); w=np.clip(bb(f'{s_} Calf')+bb(f'{s_} Thigh')*halus(-.08,.02,t),0,1)
        gs=np.maximum(np.maximum(gelendong(al,t,-151,27,-.04,.60,condong=8,puncak=.52),gelendong(al,t,153,25,-.04,.55,condong=-8,puncak=.52)),gelendong(al,t,180,34,.50,.86,puncak=.30)); S[...,OID['betis']]=np.maximum(S[...,OID['betis']],gs*w*serat(al*.22,.14))
    S[...,0]=0; return np.clip(S,0,1)
def isi_tepi(im,isi,r=6):
    """rentangkan warna ke luar pulau UV supaya tidak ada garis di sambungan"""
    d,lb=cv2.distanceTransformWithLabels((~isi).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(isi); pt=np.zeros(lb.max()+1,int); pt[lb[ys,xs]]=np.arange(len(ys)); m=(~isi)&(d<=r); o=im.copy(); j=pt[lb[m]]; o[m]=im[ys[j],xs[j]]; return o
if __name__=='__main__':
    for n in 'fm':
        d=np.load(f'{n}.npz'); a=0
        for gi,(nm,uk) in enumerate((('badan',768),('kepala',512))):
            tri=d['tri'][a:a+d['grup'][gi]]; a+=d['grup'][gi]; A,isi=raster(d['pos'],d['nor'],d['W'],d['uv'],tri,uk); S=bentuk(n,A); S[~isi]=0
            o=np.argsort(-S,-1)[...,:2]; w=np.take_along_axis(S,o,-1); w=np.round(w*63)/63; o[w<.03]=0; w[w<.03]=0
            im=np.stack([o[...,0]*16+o[...,1],np.round(w[...,0]*255),np.round(w[...,1]*255)],-1).astype('u1'); im=isi_tepi(im,isi); Image.fromarray(im).save(f'web/tex/{n}_{nm}_o.webp',lossless=True,quality=90,method=6)
            import os; print(n,nm,{OTOT[i]:int((S[...,i]>.5).sum()) for i in range(1,16) if (S[...,i]>.5).any()},os.path.getsize(f'web/tex/{n}_{nm}_o.webp')//1024,'KB')
