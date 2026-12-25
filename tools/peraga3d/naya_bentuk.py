"""
Bangun bentuk Naya, peraga wanita bergaya anime: proporsi dewasa, baju olahraga, sepatu, gelang & jam, rambut kuncir panjang.
Dasar badan & muka: naya_dasar.npz (VRoid, CC0). Pakaian, sepatu, aksesori, tutup kepala rambut dan kuncir dibuat di sini.
  python3 naya_bentuk.py            -> n.npz (dibaca rangka.py, kemas_naya.py, naya_warna.py)
"""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree, ConvexHull
from olah_mesh import TULANG, EKSTRA, IDX, INDUK, halus
SEMUA=TULANG+EKSTRA; NB=len(SEMUA); SK=1.05; TORSO=1.10
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def satu(t,n=1): w=np.zeros((n,NB)); w[:,IDX[t]]=1; return w

def normal_halus(P,T,gabung=True):
    """normal titik rata-rata luas; titik dengan posisi sama (sambungan UV) digabung"""
    if gabung: _,inv=np.unique(np.round(P*200).astype(int),axis=0,return_inverse=True); inv=inv.ravel()
    else: inv=np.arange(len(P))
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); S=np.zeros((inv.max()+1,3))
    for k in range(3): np.add.at(S,inv[T[:,k]],n)
    return nrm(S)[inv]
def tetangga(P,T):
    _,inv=np.unique(np.round(P*200).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; e=inv[e]; e=np.unique(np.sort(np.r_[e,e[:,::-1]],1),axis=0); return inv,n,e[e[:,0]!=e[:,1]]
def haluskan(P,T,kali,kunci=None,kuat=.5):
    """perhalus Laplace; kunci = bobot 0..1 yang tidak boleh bergeser"""
    inv,n,e=tetangga(P,T); X=np.zeros((n,3)); X[inv]=P; g=np.ones(n) if kunci is None else np.zeros(n)
    if kunci is not None: g[inv]=1-kunci
    dj=np.bincount(e.ravel(),minlength=n).astype(float)
    for _ in range(kali):
        S=np.zeros((n,3)); np.add.at(S,e[:,0],X[e[:,1]]); np.add.at(S,e[:,1],X[e[:,0]]); X+=(S/np.maximum(dj,1)[:,None]-X)*(kuat*g*(dj>0))[:,None]
    return X[inv]

# ── badan dasar ──
D=np.load('naya_dasar.npz')
def proporsi():
    K=D['K'].copy(); S={t:np.eye(3) for t in TULANG}
    for s in 'LR':
        S[f'{s} Thigh']=S[f'{s} ThighA']=np.diag([1,1,1.035]); S[f'{s} Calf']=np.diag([1.02,1.02,1.0])
        for q in ('UpperArmA','UpperArm','Forearm','ForearmT'): S[f'{s} {q}']=np.diag([1,1.05,1])
    for q in ('Spine','Spine1','Spine2'): S[q]=np.diag([1,1,TORSO])
    S['Head']=np.diag([.955,.935,.965]); K2=np.zeros_like(K)
    for t in TULANG:
        p=INDUK[t]
        if t.startswith('Kuncir'): continue
        K2[IDX[t]]=K[IDX[t]] if p is None else K2[IDX[p]]+S[p]@(K[IDX[t]]-K[IDX[p]])
    def ub(P,W): return sum(W[:,IDX[t]][:,None]*(K2[IDX[t]]+(P-K[IDX[t]])@S[t].T) for t in TULANG if W[:,IDX[t]].any())*SK
    return ub,K2*SK,S
def bagi_puntir(co,W,K):
    k=lambda t:K[IDX[t]]
    for s in 'LR':
        a,b,c=k(f'{s} UpperArm'),k(f'{s} Forearm'),k(f'{s} Hand'); tt=lambda p,q:((co-p)@(q-p))/((q-p)@(q-p))
        w=W[:,IDX[f'{s} UpperArm']].copy(); t=halus(.05,.85,tt(a,b)); W[:,IDX[f'{s} UpperArmA']]=w*(1-t); W[:,IDX[f'{s} UpperArm']]=w*t
        w=W[:,IDX[f'{s} Forearm']].copy(); t=halus(.15,.95,tt(b,c)); W[:,IDX[f'{s} ForearmT']]=w*t; W[:,IDX[f'{s} Forearm']]=w*(1-t)
        a,b=k(f'{s} Thigh'),k(f'{s} Calf'); w=W[:,IDX[f'{s} Thigh']].copy(); t=halus(.05,.8,tt(a,b)); W[:,IDX[f'{s} ThighA']]=w*(1-t); W[:,IDX[f'{s} Thigh']]=w*t
    return W
ub,K60,_=proporsi()
HZ=K60[IDX['Head']][2]-50.2; DH=np.array([0,0,HZ]); ZS=K60[IDX['Spine']][2]
def zt(z): return ZS+(z-ZS)*TORSO      # tinggi di torso contoh -> torso Naya
K=np.zeros((NB,3)); K[:60]=K60; k=lambda t:K[IDX[t]]
lebarkan=lambda W:np.c_[W,np.zeros((len(W),NB-60))]

def badan():
    P,U,W=ub(D['badan_P'],D['badan_W']),D['badan_U'],D['badan_W'].copy()
    T0,T1,T2=D['badan_t0'],D['badan_t1'],D['badan_t2']
    # dada dibuat lebih rata (baju olahraga menekan), pinggang sedikit lebih tegap
    N=normal_halus(P,np.r_[T0,T1,T2]); ba=W[:,[IDX[t] for t in('Spine','Spine1','Spine2')]].sum(1)
    z=P[:,2]; j=halus(zt(17),zt(22),z)*(1-halus(zt(31),zt(36),z))*ba; x0=7.6+.02*(z-20); lb=np.maximum(P[:,0]-x0,0); P[:,0]-=lb*.46*j
    pg=np.exp(-((z-zt(14.5))/7.7)**2)*ba; P[:,1]*=1+.045*pg
    # telapak kaki & jari di dalam sepatu tidak dibuat
    sol=P[np.unique(T1),2].min(); T1=T1[(P[T1][...,2]>sol+5.2).all(1)]; T=np.r_[T0,T1,T2]; v,inv=np.unique(T,return_inverse=True)
    return P[v],U[v],bagi_puntir(P[v],W[v],K60),inv.reshape(-1,3),sol
B_P,B_U,B_W,B_T,SOL=badan(); B_N=normal_halus(B_P,B_T)
KK=k('L Foot'); B_ASLI=B_P.copy()

# ── batas pakaian (dipakai juga naya_warna.py) ── semua dalam cm pada pose bawaan
PINGGANG=3.0; KELIM=-17.2; KETAT=-23.0; KELIM_ATAS=zt(14.6)
def di_badan(P,W): return W[:,[IDX[t] for t in('Pelvis','Spine','Spine1','Spine2','Neck','L Clavicle','R Clavicle')]].sum(1)
def depan_halus(x): return halus(-3.2,2.6,x)      # 1 depan, 0 belakang; halus supaya tali bahu menyambung
def jarak_leher(y,z,x):
    """jarak (cm) ke garis leher berbentuk setengah elips; >0 = di dalam kain"""
    w=depan_halus(x); H=10.5*w+7.5*(1-w); zc=(zt(33.0)*w+zt(37.4)*(1-w))+H; A=6.35; a=np.abs(y); v=np.maximum(zc-z,0); F=np.sqrt((a/A)**2+(v/H)**2)+1e-6; return (F-1)*F/np.sqrt((a/A**2)**2+(v/H**2)**2+1e-9)
def garis_lengan(z,x):
    """|y| batas lubang lengan untuk tinggi z"""
    w=depan_halus(x); f=9.1+3.7*(1-halus(zt(27.0),zt(36.0),z))**1.4; b=8.8+4.2*(1-halus(zt(27.0),zt(36.0),z))**1.35; return f*w+b*(1-w)
def jarak_atasan(P):
    """>0 di dalam atasan (cm, perkiraan)"""
    y,z=P[:,1],P[:,2]; dp=P[:,0]; d1=jarak_leher(y,z,dp); d2=garis_lengan(z,dp)-np.abs(y); d3=z-KELIM_ATAS; return np.minimum(np.minimum(d1,d2),d3)
def garis_pinggang(x): return PINGGANG+2.6*(1-halus(-7.5,3.5,x))      # lebih tinggi di belakang
def sudut_paha(P):
    """derajat keliling paha: 0 depan, 90 luar, 180 belakang, -90 dalam"""
    s=np.where(P[:,1]>=0,1,-1); return np.degrees(np.arctan2(P[:,1]*s-7.6*SK,P[:,0]+.4))
def kelim_celana(a): return KELIM+5.2*np.exp(-((a-92)/20.0)**2)
def jarak_celana(P):
    a=sudut_paha(P); return np.minimum(garis_pinggang(P[:,0])-P[:,2],(P[:,2]-kelim_celana(a))*.93)

def lapisan(jarak,tebal,pinggir=1.6,pilih=None):
    """salin bagian badan yang tertutup pakaian lalu dorong keluar; UV sama dengan badan"""
    d=jarak(B_P); m=d>-pinggir
    if pilih is not None: m&=pilih
    T=B_T[m[B_T].any(1)&((d[B_T]>-max(pinggir*2.2,5.5))&(True if pilih is None else pilih[B_T])).all(1)]; v,inv=np.unique(T,return_inverse=True); return v,inv.reshape(-1,3),d[v]
def luar_badan(P,jarak):
    """dorong kain supaya selalu di luar kulit"""
    dd,ii=cKDTree(B_ASLI).query(P,k=4); s=((P[:,None]-B_ASLI[ii])*B_N[ii]).sum(2).min(1); return P+B_N[ii[:,0]]*(np.maximum(jarak-s,0)*(dd[:,0]<3))[:,None]
def atasan():
    v,T,d=lapisan(jarak_atasan,.4,pilih=di_badan(B_P,B_W)>.35); P=B_P[v].copy(); N=B_N[v]
    # kain meregang lurus di antara lekuk dada: ikuti selubung cembung tiap irisan
    dp=(N[:,0]>-.1)&(np.abs(P[:,1])<9.5)&(P[:,2]>zt(16))&(P[:,2]<zt(34)); Q=B_P[(np.abs(B_P[:,1])<10)&(B_P[:,0]>0)&(di_badan(B_P,B_W)>.6)]; X=P[:,0].copy()
    for i in np.where(dp)[0]:
        s=Q[np.abs(Q[:,2]-P[i,2])<1.3]
        if len(s)<6: continue
        h=s[ConvexHull(s[:,:2]).vertices]; h=h[h[:,0]>0]; o=np.argsort(h[:,1]); X[i]=max(X[i],np.interp(P[i,1],h[o,1],h[o,0]))
    P[:,0]=X; P=haluskan(P,T,3,kunci=np.maximum(1-dp*.9,1-halus(.6,2.4,d))); P=P+normal_halus(P,T)*.42; P=luar_badan(P,.40); return P,B_U[v],lebarkan(B_W[v]),T
def selubung(P,arah,z0,z1,lebar):
    """kain terbentang lurus di atas lekukan: ikuti selubung cembung tiap irisan mendatar; arah +1 depan, -1 belakang"""
    Q=B_ASLI[(np.abs(B_ASLI[:,1])<lebar+3)&(B_ASLI[:,0]*arah>-1)&(np.abs(B_ASLI[:,2])<40)]; X=P[:,0].copy()
    for i in np.where((P[:,2]>z0)&(P[:,2]<z1)&(np.abs(P[:,1])<lebar)&(P[:,0]*arah>0))[0]:
        s=Q[np.abs(Q[:,2]-P[i,2])<1.2]
        if len(s)<6: continue
        h=s[ConvexHull(s[:,:2]).vertices]; h=h[h[:,0]*arah>0]; o=np.argsort(h[:,1]); g=np.interp(P[i,1],h[o,1],h[o,0]); X[i]=max(X[i],g) if arah>0 else min(X[i],g)
    P=P.copy(); P[:,0]=X; return P
def celana():
    v,T,d=lapisan(jarak_celana,.5,pinggir=3.4,pilih=B_P[:,2]<12); P0=B_P[v]; a=sudut_paha(P0); z=P0[:,2]; tr=halus(PINGGANG-1.5,KELIM,z) if False else np.clip((PINGGANG-1.0-z)/(PINGGANG-1.0-KELIM),0,1)
    P=haluskan(P0,T,10,kunci=halus(PINGGANG-1.5,PINGGANG+1.5,z)); P=selubung(P,-1,-8.5,7,9.5); P=selubung(P,1,-7.5,4,8); P=haluskan(P,T,3,kunci=halus(PINGGANG-1.5,PINGGANG+1.5,z)); N=normal_halus(P,T)
    dalam=np.exp(-((((a+90+180)%360)-180)/50.0)**2); t=.55+(1.9*tr**1.1)*(1-.80*dalam)+.35*np.sin(np.radians(a*3+20))*tr*(1-dalam)
    P=P+N*t[:,None]
    # jangan menembus badan
    P=luar_badan(P,.40)
    # sisi dalam kedua paha tidak saling menembus
    sd=np.sign(P0[:,1]); P[:,1]=np.where((np.abs(P[:,1])<.25)|(P[:,1]*sd<0),sd*np.minimum(np.abs(P0[:,1]),.25)*1.0,P[:,1]); return P,B_U[v],lebarkan(B_W[v]),T
# kaus kaki sedikit menonjol
KAUS=SOL+21.5
def di_bawah_kain():
    """kulit yang tertutup atasan & celana ditarik ke dalam supaya tidak tembus saat menekuk"""
    a=halus(.5,1.8,jarak_atasan(B_ASLI))*(di_badan(B_P,B_W)>.35); b=halus(.6,2.0,jarak_celana(B_ASLI))*(B_ASLI[:,2]<12)*(B_ASLI[:,2]>KELIM); B_P[:]=B_P-B_N*(.38*a+.30*b)[:,None]
def kaus_kaki(): B_P[:]=B_P+B_N*(.28*halus(KAUS+.25,KAUS-.35,B_P[:,2]) if False else .28*(1-halus(KAUS-.35,KAUS+.25,B_P[:,2])))[:,None]

# ── alat bangun ──
def kisi(P,nu,nv,tutup_u=False):
    """segitiga untuk kisi titik nu x nv (urut baris u)"""
    T=[]; U=nu if tutup_u else nu-1
    for i in range(U):
        for j in range(nv-1): a,b,c,d=i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+j+1,i*nv+j+1; T+=[[a,b,c],[a,c,d]]
    return np.array(T)
def keluar_dari(P,T,pusat):
    """balik segitiga supaya menghadap menjauhi pusat"""
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); c=P[T].mean(1)-pusat; m=(n*c).sum(1)<0; T=T.copy(); T[m]=T[m][:,::-1]; return T
class Bagian:
    def __init__(s): s.P,s.U,s.W,s.T,s.L,s.n=[],[],[],[],[],0
    def tambah(s,P,U,W,T,lebar=1.0): s.P.append(P); s.U.append(U); s.W.append(W); s.T.append(np.asarray(T)+s.n); s.L.append(np.broadcast_to(np.asarray(lebar,float),(len(P),)).copy()); s.n+=len(P)
    def jadi(s): P=np.concatenate(s.P); T=np.concatenate(s.T); return P,normal_halus(P,T),np.concatenate(s.U),np.concatenate(s.W),T,np.concatenate(s.L)

# ── sepatu ── (kiri; kanan dicerminkan)  atlas `lain`: atas sepatu u0..1 v0...5, dinding sol v.5...62, alas v.62...80, aksesori .80..1
def sepatu():
    F,J=k('L Foot'),k('L Toe0'); x0,x1=F[0]-6.9,J[0]+7.2; pj=x1-x0; yc=F[1]+.55; alas=SOL-2.5; M=30; s=.5-.5*np.cos(np.pi*np.linspace(0,1,M)); x=x0+pj*s
    lebarL=np.interp(s,[0,.012,.05,.15,.32,.5,.68,.80,.90,.96,.99,1],[.03,.95,2.0,3.05,3.35,3.75,4.45,4.35,3.45,2.2,1.05,.03]); lebarD=np.interp(s,[0,.012,.05,.15,.32,.5,.68,.80,.90,.96,.99,1],[.03,.95,2.0,3.05,3.15,3.05,3.75,3.85,3.25,2.2,1.05,.03])
    cs=lambda a,b:CubicSpline(a,b)(s)
    miring=cs([0,.3,.6,.85,1],[0,.0,.05,-.25,-.55])
    tinggi=np.interp(s,[0,.03,.08,.16,.30,.40,.50,.62,.75,.86,.95,.99,1],[3.4,7.6,9.6,9.9,9.3,9.4,8.6,7.0,5.7,4.9,3.7,2.5,1.2]); tinggi=np.convolve(np.r_[tinggi[:1]]*1 if False else np.pad(tinggi,1,mode='edge'),[.25,.5,.25],'valid')
    sol_t=np.interp(s,[0,.1,.35,.7,.9,1],[3.3,3.1,2.8,2.35,2.2,2.5]); naik=np.interp(s,[0,.08,.8,1],[.45,0,0,.95])
    H=13; P=[];U=[]
    for i in range(M):
        for q in range(H):
            a=np.pi*q/(H-1); c,ss=np.cos(a),np.sin(a); w=lebarL[i] if c>0 else lebarD[i]; pw=.62 if s[i]<.45 else .78
            y=yc+miring[i]+w*np.sign(c)*abs(c)**pw; zt=tinggi[i]*ss**(.80 if s[i]<.45 else .92); P.append([x[i],y,alas+sol_t[i]+naik[i]*.6+zt-.35]); U.append([s[i],.5*q/(H-1)])
    P=np.array(P); T=kisi(P,M,H); out=[(P,np.array(U),keluar_dari(P,T,np.array([(x0+x1)/2,yc,alas+3.0])))]
    # sol: keliling tertutup
    ku=np.r_[np.arange(M),np.arange(M)[::-1]]; sg=np.r_[np.ones(M),-np.ones(M)]; ring=[]; n=len(ku); V=5
    for z_,g in ((0.0,.10),(.18,.42),(.55,.52),(.86,.40),(1.0,.05)):
        for m_ in range(n):
            i=ku[m_]; w=(lebarL if sg[m_]>0 else lebarD)[i]; gx=g*np.interp(s[i],[0,.12,.88,1],[-1,0,0,1]); ring.append([x[i]+gx,yc+miring[i]+sg[m_]*(w+g),alas+naik[i]*(1-.35*z_)+sol_t[i]*z_])
    P2=np.array(ring).reshape(V,n,3).transpose(1,0,2).reshape(-1,3); U2=np.array([[(m_/n) ,.5+.12*v_/(V-1)] for m_ in range(n) for v_ in range(V)]); T2=kisi(P2,n,V,True); c=np.array([(x0+x1)/2,yc,alas+1.2]); T2=keluar_dari(P2,T2,c); out.append((P2,U2,T2))
    P3=np.array([[x[i],yc+miring[i]+q*(lebarL if q>0 else lebarD)[i]*1.02,alas+naik[i]] for i in range(M) for q in (-1,0,1)]); U3=np.array([[s[i],.62+.09*(q+1)] for i in range(M) for q in(-1,0,1)]); T3=kisi(P3,M,3); n3=np.cross(P3[T3[:,1]]-P3[T3[:,0]],P3[T3[:,2]]-P3[T3[:,0]]); T3[n3[:,2]>0]=T3[n3[:,2]>0][:,::-1]; out.append((P3,U3,T3))
    # lidah & kerah empuk
    kr=[]; uk=[]; nk,mk=26,7
    for i in range(nk):
        a=2*np.pi*i/nk; cx=F[0]-.35+4.05*np.cos(a); cy=yc-.40+3.05*np.sin(a); cz=alas+sol_t[8]+8.15+.95*max(-np.cos(a),0)**1.5+1.0*max(np.cos(a),0)**2
        for q in range(mk): b=2*np.pi*q/mk; r=.50; kr.append([cx+np.cos(a)*r*np.cos(b),cy+np.sin(a)*r*np.cos(b),cz+r*1.15*np.sin(b)]); uk.append([.02+.10*i/nk,.82+.03*q/mk])
    P4=np.array(kr); T4=[]
    for i in range(nk):
        for q in range(mk): a_,b_,c_,d_=i*mk+q,((i+1)%nk)*mk+q,((i+1)%nk)*mk+(q+1)%mk,i*mk+(q+1)%mk; T4+=[[a_,b_,c_],[a_,c_,d_]]
    T4=np.array(T4); pc=np.repeat(P4.reshape(nk,mk,3).mean(1),mk,0); n4=np.cross(P4[T4[:,1]]-P4[T4[:,0]],P4[T4[:,2]]-P4[T4[:,0]]); m4=(n4*(P4[T4].mean(1)-pc[T4].mean(1))).sum(1)<0; T4[m4]=T4[m4][:,::-1]; out.append((P4,np.array(uk),T4))
    return out,alas
# ── gelang, jam, ikat rambut ──
def tabung(pusat,sumbu,rx,panjang,tebal,uv,nk=22,acuan=np.array([0,0,1.0]),ry=None):
    """gelang mengelilingi `sumbu`; uv=(u0,u1,v0,v1)"""
    ry=rx if ry is None else ry; a_=nrm(sumbu); e1=nrm(acuan-a_*(acuan@a_)); e2=np.cross(a_,e1); prof=[(-.5,0),(-.46,.75),(-.30,1.0),(.30,1.0),(.46,.75),(.5,0)]; P=[];U=[]
    for i in range(nk+1):
        t=2*np.pi*i/nk
        for q,(h,g) in enumerate(prof): r=np.array([rx,ry])+tebal*g; P.append(pusat+a_*h*panjang+e1*np.cos(t)*r[0]+e2*np.sin(t)*r[1]); U.append([uv[0]+(uv[1]-uv[0])*i/nk,uv[2]+(uv[3]-uv[2])*(h+.5)])
    P=np.array(P); T=kisi(P,nk+1,len(prof)); c=np.repeat(P.reshape(nk+1,len(prof),3).mean(1)*0+pusat,1,0); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); m=(n*(P[T].mean(1)-pusat)).sum(1)<0; T[m]=T[m][:,::-1]; return P,np.array(U),T
def kotak(pusat,ex,ey,ez,uk,uv):
    """balok bersudut tumpul (muka atas = +ez)"""
    a,b,c=uk; P=[];U=[];lap=[(0,1.0),(.62,1.0),(.9,.90),(1.0,.72)]; sud=[(1,.55),(.55,1),(-.55,1),(-1,.55),(-1,-.55),(-.55,-1),(.55,-1),(1,-.55)]
    for h,g in lap:
        for x,y in sud: P.append(pusat+ex*x*a*g+ey*y*b*g+ez*h*c); U.append([(x*g+1)/2,(y*g+1)/2])
    P.append(pusat+ez*c); U.append([.5,.5]); T=[]
    for l in range(3):
        for i in range(8): p,q=l*8+i,l*8+(i+1)%8; T+=[[p,q,q+8],[p,q+8,p+8]]
    for i in range(8): T.append([24+i,24+(i+1)%8,32])
    P=np.array(P); T=keluar_dari(P,np.array(T),pusat+ez*c*.3); U=np.array(U); U[:,0]=uv[0]+U[:,0]*(uv[1]-uv[0]); U[:,1]=uv[2]+(1-U[:,1])*(uv[3]-uv[2]); return P,U,T

# ── muka ──
def dewasa(P):
    """muka sedikit lebih panjang & tirus, mata sedikit lebih kecil"""
    P=P.copy(); kh=k('Head'); z=P[:,2]-kh[2]; t=halus(6.2,-3.5,z) if False else 1-halus(-3.5,6.2,z); dpn=halus(1.0,5.0,P[:,0]-kh[0]); P[:,2]-=.62*t*dpn; P[:,1]*=1-.055*np.exp(-((z-0.2)/3.0)**2)*dpn
    for s in (1,-1):
        c=np.array([0,s*3.62,54.9+HZ]); r=np.sqrt(((P[:,1]-c[1])/3.4)**2+((P[:,2]-c[2])/3.0)**2); w=(1-halus(.75,1.45,r))*dpn; P[:,1]=P[:,1]+(c[1]-P[:,1])*.035*w; P[:,2]=P[:,2]+(c[2]-P[:,2])*.085*w
    return P
def muka():
    W=D['muka_W']; P0=ub(D['muka_P'],W); P=dewasa(P0); M={}
    for q in D.files:
        if q.startswith('morf_'): M[q[5:]]=dewasa(ub(D['muka_P']+D[q],W))-P
    return P,D['muka_U'],lebarkan(W),M
ATLAS=dict(kulit=(0,.5,0,.5),iris=(.5,1,0,.25),putih=(.5,1,.25,.375),garis=(.5,1,.375,.5),alis=(.5,1,.5,.625),bulu=(.5,1,.625,.75),mulut=(0,.25,.5,.75),kilau=(.5,1,.75,1))   # u0,u1,v0,v1 di atlas muka
def ke_atlas(U,n): a=ATLAS[n]; return np.c_[a[0]+U[:,0]*(a[1]-a[0]),a[2]+U[:,1]*(a[3]-a[2])]

# ── rambut ──
def bentuk_kepala():
    """jari-jari tengkorak sebagai fungsi arah dari pusat kepala"""
    A=ub(D['badan_P'],D['badan_W'])[np.unique(D['badan_t3'])]; Bm=dewasa(ub(D['muka_P'],D['muka_W']))[np.unique(D['muka_t7'])]; Q=np.r_[A,Bm]; C=np.array([-1.9,0,60.4])+DH; d=Q-C; r=np.linalg.norm(d,axis=1); u=d/r[:,None]; t=cKDTree(u)
    def f(a):
        dd,ii=t.query(nrm(a),k=9); w=1/(dd+.03)**2; return (r[ii]*w).sum(-1)/w.sum(-1)
    return C,f
def helai(C,lebar,tebal,luar,u0=0.0,u1=.25,v0=0.0,v1=1.0):
    """satu untai rambut: penampang lensa runcing sepanjang kurva C"""
    n=len(C); T=nrm(np.gradient(C,axis=0)); N=nrm(luar-T*(luar*T).sum(1,keepdims=True)); Bn=np.cross(T,N); pf=[(-1,0),(-.62,.62),(0,1.0),(.62,.62),(1,0),(0,-.55)]; m=len(pf); P=[];U=[]
    pj=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; pj/=pj[-1]
    for i in range(n):
        for q,(a,b) in enumerate(pf): P.append(C[i]+Bn[i]*a*lebar[i]+N[i]*b*tebal[i]); U.append([u0+(u1-u0)*((a+1)/2 if q<5 else .5),v0+(v1-v0)*pj[i]])
    T_=[]
    for i in range(n-1):
        for q in range(m): a,b,c,d=i*m+q,i*m+(q+1)%m,(i+1)*m+(q+1)%m,(i+1)*m+q; T_+=[[a,b,c],[a,c,d]]
    P=np.array(P); T_=np.array(T_); pc=np.repeat(C,m,0); nn=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]); s=(nn*(P[T_].mean(1)-pc[T_].mean(1))).sum(1)<0; T_[s]=T_[s][:,::-1]; return P,np.array(U),T_
IKAT=np.array([-9.3,0,69.6])+DH; ARAH_IKAT=nrm(np.array([-.72,0,.69]))
# garis tengah kuncir (pose bawaan): naik sedikit dari ikatan lalu jatuh bergelombang sampai pinggang
TENGAH=np.array([[-9.3,0,69.6],[-12.6,0,72.0],[-16.6,.2,71.6],[-20.0,.4,67.6],[-21.6,.4,61.4],[-21.4,.1,54.0],[-20.0,-.3,46.0],[-18.8,-.4,37.8],[-18.6,-.1,29.6],[-19.8,.3,21.6],[-21.6,.4,14.2]])+DH
def kurva(titik,n):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(titik,axis=0),axis=1))]; c=CubicSpline(t,titik); h=c(np.linspace(0,t[-1],400)); p=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,p[-1],n),p,h[:,q]) for q in range(3)],1),p[-1]
RUAS=6
def sendi_kuncir(): c,_=kurva(TENGAH,RUAS+1); return c
def bobot_kuncir(t):
    """t 0..1 sepanjang kuncir -> bobot halus antar ruas"""
    W=np.zeros((len(t),NB)); x=np.clip(t,0,1)*RUAS-.5; i=np.floor(x).astype(int); f=x-i; f=f*f*(3-2*f)
    for a,w in ((i,1-f),(i+1,f)): b=np.clip(a,0,RUAS-1); W[np.arange(len(t)),IDX['Kuncir1']+np.where(b<2,b,b-2+IDX['Kuncir3']-IDX['Kuncir1'])]+=w
    return W
def kuncir(rng):
    out=[]; Cn,L=kurva(TENGAH,200); T=nrm(np.gradient(Cn,axis=0)); Yb=np.array([0,1.0,0]); Nn=nrm(np.cross(Yb,T)); tt=np.linspace(0,1,200)
    def di(t): return np.stack([np.interp(t,tt,Cn[:,q]) for q in range(3)],1),nrm(np.stack([np.interp(t,tt,Nn[:,q]) for q in range(3)],1))
    daftar=[(j*2*np.pi/9+.17,1.0,.80+.20*((j*5)%9)/8,1) for j in range(9)]+[(j*2*np.pi/6+.5,.48,.90+.12*((j*3)%6)/5,1) for j in range(6)]+[(.9,1.18,.60,0),(2.4,1.2,.52,0),(4.0,1.22,.66,0),(5.4,1.18,.56,0)]
    for q,(a,rr,pj,besar) in enumerate(daftar):
        n=17; s=np.linspace(0,1,n); t=s*pj; c,Nl=di(t); R=(1.15+4.75*np.sin(np.pi*np.clip(t*.93+.02,0,1))**.75*(1-.25*t))*rr; f=rng.uniform(0,6.28); a_=a+.35*np.sin(2.2*np.pi*t+f)*t+.25*t
        R=R+1.5*t*t*np.sin(3.1*np.pi*t+f)*rr; arah=Nl*np.cos(a_)[:,None]+Yb*np.sin(a_)[:,None]; C=c+arah*R[:,None]
        lb=(3.35 if besar else 1.3)*np.where(rr<.6,.95,1.0)*np.clip(np.minimum((s+.10)/.34,1),0,1)**.8*(1-np.clip((s-.42)/.58,0,1)**1.9)**.9+.02; tb=lb*.42+.05; tb[-1]=.01; lb[-1]=.02
        P,U,Tr=helai(C,lb,tb,arah,u0=.25*(q%4),u1=.25*(q%4)+.25); tw=np.repeat(t,6); out.append((P,U,bobot_kuncir(tw),Tr))
    return out
def tutup_kepala():
    """rambut tersisir rapat dari garis rambut ke ikatan kuncir"""
    C,f=bentuk_kepala(); gr=np.array([[8.6,0,66.6],[8.0,3.4,66.2],[6.0,6.4,64.6],[4.0,8.2,62.0],[3.2,8.75,59.2],[2.1,9.05,56.6],[.9,9.2,58.4],[-1.9,9.4,59.9],[-4.9,9.15,57.6],[-6.9,7.95,52.6],[-8.6,5.6,50.2],[-9.9,2.8,49.0],[-10.3,0,48.6]])+DH; gr=np.r_[gr,(gr*[1,-1,1])[1:-1][::-1]]
    t=np.arange(len(gr)+1); cs=CubicSpline(t,np.r_[gr,gr[:1]],bc_type='periodic'); NA,NS=84,15; P=[];U=[]; dT=nrm(IKAT-C); rT=np.linalg.norm(IKAT-C)
    for i in range(NA):
        H=cs(i/NA*len(gr)); dh=nrm(H-C); sud=np.arccos(np.clip(dh@dT,-1,1)); alur=(.10 if i%2 else -.06)+.07*np.sin(i*2.3)
        for j in range(NS):
            s=j/(NS-1); e=s**1.05; d=nrm((np.sin((1-e)*sud)*dh+np.sin(e*sud)*dT)/max(np.sin(sud),1e-6)); r=f(d)
            off=.30+1.35*halus(0,.30,s)+alur*np.sin(np.pi*min(s*1.15,1)); r=r+off
            p=C+d*r
            if s>.80: # mengerucut ke ikatan
                w=halus(.80,1,s); e1=nrm(np.cross(ARAH_IKAT,[0,1.0,0])); e2=np.cross(ARAH_IKAT,e1); q=p-C-dT*((p-C)@dT); a=np.arctan2(q@e2,q@e1) if np.linalg.norm(q)>1e-6 else 0; tj=IKAT+(e1*np.cos(a)+e2*np.sin(a))*1.35-ARAH_IKAT*.35; p=p*(1-w)+tj*w
            P.append(p); U.append([i/NA*6,s])
        U[-NS:]=[[q[0]%1.0,q[1]] for q in U[-NS:]]
    # tutup sambungan u: gandakan kolom di kelipatan 1
    P=np.array(P); T=kisi(P,NA,NS,True); U=np.array(U); T=keluar_dari(P,T,C); PT=P[T]; UT=U[T].copy(); mx=UT[...,0].max(1); mn=UT[...,0].min(1); r=(mx-mn)>.5; UT[r]=np.where((UT[r][...,0]<.5)[...,None],UT[r]+[1,0],UT[r]); kk=np.c_[T.reshape(-1,1),np.round(UT.reshape(-1,2)*4096)].astype(int); u,ix,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True)
    return P[u[:,0]],UT.reshape(-1,2)[ix],satu('Head',len(u)),inv.reshape(-1,3)
def poni():
    """poni & helai samping dari contoh rambut CC0 yang sama (untai 6-21)"""
    import os
    Z=np.load('naya_poni.npz'); out=[]
    for i in range(16):
        P=ub(Z[f'P{i}'],np.eye(60)[[IDX['Head']]*len(Z[f'P{i}'])]); U=Z[f'U{i}'].copy(); T=Z[f'T{i}']; U-=U.min(0); U/=np.maximum(U.max(0),1e-6)
        if np.corrcoef(U[:,1],P[:,2])[0,1]>0: U[:,1]=1-U[:,1]
        U[:,0]=.25*(i%4)+.25*U[:,0]; samping=i>=8; W=satu('Head',len(P))
        if samping: s='L' if P[:,1].mean()>0 else 'R'; w=halus(.35,.85,(63.5+HZ-P[:,2])/16.0); W=W*(1-w)[:,None]+satu(f'Poni{s}',len(P))*w[:,None]
        out.append((P,U,W,T))
    return out
def kulit_kepala():
    v,inv=np.unique(D['badan_t3'],return_inverse=True); P=ub(D['badan_P'],D['badan_W'])[v]; C=np.array([-1.9,0,60.4])+DH; P=C+(P-C)*1.012; U=np.tile([.5,.06],(len(P),1)); return P,U,satu('Head',len(P)),inv.reshape(-1,3)
def ikat_rambut():
    a_=ARAH_IKAT; e1=nrm(np.cross(a_,[0,1.0,0])); e2=np.cross(a_,e1); nk,mk=28,8; P=[];U=[]; c=IKAT+a_*.55
    for i in range(nk):
        t=2*np.pi*i/nk; R=2.05+.16*np.sin(7*t); r=.92+.13*np.sin(9*t+1)
        for q in range(mk): b=2*np.pi*q/mk; P.append(c+(e1*np.cos(t)+e2*np.sin(t))*(R+r*.8*np.cos(b))+a_*r*1.05*np.sin(b)); U.append([.14+.10*i/nk,.82+.05*(q/mk)])
    P=np.array(P); T=[]
    for i in range(nk):
        for q in range(mk): a,b,c_,d=i*mk+q,((i+1)%nk)*mk+q,((i+1)%nk)*mk+(q+1)%mk,i*mk+(q+1)%mk; T+=[[a,b,c_],[a,c_,d]]
    T=np.array(T); pc=np.repeat(P.reshape(nk,mk,3).mean(1),mk,0); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); m=(n*(P[T].mean(1)-pc[T].mean(1))).sum(1)<0; T[m]=T[m][:,::-1]; return P,np.array(U),satu('Kuncir1',len(P))*.5+satu('Head',len(P))*.5,T
def jepit(pusat,luar,atas):
    """jepit rambut: daun kembar toska"""
    ez=nrm(luar); ex=nrm(atas-ez*(atas@ez)); ey=np.cross(ez,ex); P=[];U=[];T=[]; n0=0
    for miring_,pj,lb in ((-.42,2.5,.52),(.42,2.5,.52),(1.35,1.5,.42)):
        ax=ex*np.cos(miring_)+ey*np.sin(miring_); ay=np.cross(ez,ax); bt=[(0,-.35),(.45,0),(0,.35)]; tl=[(-.1,0),(.25,lb),(.55,lb*.85),(1,0),(.55,-lb*.85),(.25,-lb)]
        for h,g in ((0,1),(.22,.86)):
            for x,y in tl: P.append(pusat+ax*x*pj*(1 if x>0 else 1)+ay*y*g+ez*(h+.05)); U.append([.30+.02*h,.90])
        P.append(pusat+ax*.42*pj+ez*.42); U.append([.33,.90])
        for i in range(6): a,b=n0+i,n0+(i+1)%6; T+=[[a,b,b+6],[a,b+6,a+6],[a+6,b+6,n0+12]]
        n0+=13
    P=np.array(P); T=keluar_dari(P,np.array(T),pusat-ez*2); return P,np.array(U),satu('Head',len(P)),T

# ── rakit semua bagian ──
def tangan_titik(s,geser): a,b=k(f'{s} Forearm'),k(f'{s} Hand'); return b+(a-b)/np.linalg.norm(a-b)*geser,nrm(b-a)
def rakit():
    at,cl=atasan(),celana(); di_bawah_kain(); kaus_kaki(); rng=np.random.default_rng(4); grup=[]; M_P,M_U,M_W,MF=muka(); bag=[]
    # titik muka paling depan supaya morf cukup menyimpan titik muka
    def ambil_muka(daftar,peta_uv):
        P=[];U=[];W=[];T=[];A=[];n=0
        for q in daftar: t=D[f'muka_t{q}']; v,inv=np.unique(t,return_inverse=True); P.append(M_P[v]); U.append(ke_atlas(M_U[v],peta_uv[q])); W.append(M_W[v]); T.append(inv.reshape(-1,3)+n); A.append(v); n+=len(v)
        return [np.concatenate(q) for q in (P,U,W,T,A)]
    kP,kU,kW,kT,kA=ambil_muka([7,8],{7:'kulit',8:'kulit'}); fP,fU,fW,fT,fA=ambil_muka([1,5,0,2,3,4],{1:'putih',5:'iris',0:'mulut',2:'garis',3:'bulu',4:'alis'})
    N0=normal_halus(kP,kT); C=np.array([-1.0,0,56.6])+DH; Nb=nrm((kP-C)/np.array([1.0,.92,1.12])); depan=halus(-.2,.5,N0[:,0]); kN=nrm(N0*(1-.88*depan)[:,None]+Nb*(.88*depan)[:,None]); fN=nrm((fP-C)/np.array([1.0,.92,1.12]))
    telinga=np.isin(np.arange(len(kP)),np.unique(kT[len(D['muka_t7']):])); lk=np.where(telinga,.55,.62); nm=len(kP)+len(fP)
    bagian=[(kP,kN,kU,kW,kT,lk),(fP,fN,fU,fW,fT,np.zeros(len(fP)))]
    b0=Bagian(); b0.tambah(B_P,B_U,lebarkan(B_W),B_T,.80); P,N_,U,W,T,L=b0.jadi(); tg=W[:,[IDX[t] for t in TULANG if 'Finger' in t]].sum(1); L=L*(1-.45*tg); bagian.append((P,N_,U,W,T,L))
    b1=Bagian(); [b1.tambah(*q,.90) for q in (at,cl)]; bagian.append(b1.jadi())
    b2=Bagian(); sp,_=sepatu(); J=k('L Toe0')
    for s in (1,-1):
        c='L' if s>0 else 'R'
        for i,(P,U,T) in enumerate(sp):
            Q=P*[1,s,1]; T_=T if s>0 else T[:,::-1]; w=halus(J[0]-2.2,J[0]+2.0,P[:,0]) if i<3 else np.zeros(len(P)); W=satu(f'{c} Foot',len(P))*(1-w)[:,None]+satu(f'{c} Toe0',len(P))*w[:,None]; b2.tambah(Q,U,W,T_,.85 if i!=2 else .5)
    for s,uv,pj,tb,gs in (('L',(.40,.60,.82,.90),4.6,.42,3.6),('R',(.63,.80,.82,.90),2.0,.28,3.4)):
        c,ax=tangan_titik(s,gs); dk=B_P[(np.abs((B_P-c)@ax)<1.2)&(np.linalg.norm(B_P-c,axis=1)<6)]; q=dk-c; q=q-np.outer(q@ax,ax); c=c+q.mean(0); q=q-q.mean(0); e1=np.array([0,0,1.0]); e2=np.cross(ax,e1); rx,ry=np.abs(q@e1).max()+.12,np.abs(q@e2).max()+.12
        P,U,T=tabung(c,ax,rx,pj,tb,uv,ry=ry); W=satu(f'{s} ForearmT',len(P))*.75+satu(f'{s} Hand',len(P))*.25; b2.tambah(P,U,W,T,.7)
        if s=='R': P,U,T=kotak(c+e1*(rx+.10),ax,np.cross(e1,ax),e1,(1.75,1.55,.85),(.825,.985,.825,.985)); b2.tambah(P,U,satu('R ForearmT',len(P))*.75+satu('R Hand',len(P))*.25,T,.7)
    P,U,W,T=ikat_rambut(); b2.tambah(P,U,W,T,.8)
    Ck,f=bentuk_kepala(); pn=poni(); titik=np.concatenate([q[0] for q in pn]); ar=nrm(np.array([.62,.66,.30])); s=(titik-Ck)@ar; dk=np.linalg.norm(np.cross(titik-Ck,ar),axis=1); r=s[dk<1.6].max(); P,U,W,T=jepit(Ck+ar*(r+.12),ar,np.array([-.25,.35,1.0])); b2.tambah(P,U,W,T,.7); bagian.append(b2.jadi())
    b3=Bagian(); P,U,W,T=kulit_kepala(); b3.tambah(P,U,W,T,0.0); P,U,W,T=tutup_kepala(); b3.tambah(P,U,W,T,.75)
    for P,U,W,T in pn: b3.tambah(P,U,W,T,.75*(1-.75*halus(.80,1,U[:,1])))
    for P,U,W,T in kuncir(rng): b3.tambah(P,U,W,T,.85*(1-.8*halus(.75,1,U[:,1])))
    bagian.append(b3.jadi())
    urut=['muka','bagian_muka','badan','baju','lain','rambut']; P=np.concatenate([b[0] for b in bagian]); n0=np.cumsum([0]+[len(b[0]) for b in bagian]); T=np.concatenate([b[4]+n0[i] for i,b in enumerate(bagian)])
    # urutan gambar: badan, baju, lain, muka, rambut, bagian muka (tembus) -> diatur kemas_naya.py
    W=np.concatenate([b[3] for b in bagian]); o=np.argsort(-W,axis=1)[:,:4]; bw=np.take_along_axis(W,o,1); bw/=bw.sum(1,keepdims=True)
    KS=K.copy(); sk=sendi_kuncir()
    for i in range(RUAS): KS[IDX['Kuncir1'] if i==0 else IDX['Kuncir2'] if i==1 else IDX[f'Kuncir{i+1}']]=sk[i]
    for s,t in (('L',1),('R',-1)): KS[IDX[f'Poni{s}']]=[5.2,8.4*t,63.5+HZ]
    mf=np.stack([np.concatenate([D_[kA],D_[fA]]) for D_ in MF.values()]); _,asal=np.unique(np.round(P*200).astype(int),axis=0,return_inverse=True)
    np.savez_compressed('n.npz',pos=P.astype('f4'),nor=np.concatenate([b[1] for b in bagian]).astype('f4'),uv=np.concatenate([b[2] for b in bagian]).astype('f4'),tri=T.astype('i4'),grup=np.array([len(b[4]) for b in bagian]),nama_grup=np.array(urut),bi=o.astype('u1'),bw=bw.astype('f4'),kepala=KS,asal=asal.ravel(),W=W.astype('f4'),tulang=np.array(SEMUA),induk=np.array([IDX[INDUK[t]] if INDUK[t] else -1 for t in SEMUA]),lebar=np.concatenate([b[5] for b in bagian]).astype('f4'),morf=mf.astype('f4'),nama_morf=np.array(list(MF)),ujung_kuncir=sk[-1])
    print('titik',len(P),'segitiga',len(T),dict(zip(urut,[len(b[4]) for b in bagian])),'titik muka',nm)
if __name__=='__main__': rakit()
