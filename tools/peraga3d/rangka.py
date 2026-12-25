"""
Rangka & pemecah pose 3D (IK) untuk peraga BugarKu.
Dunia: +X depan, +Y kiri badan, +Z atas, cm. Semua rotasi global relatif terhadap pose bawaan
(sumbu tulang sejajar sumbu dunia pada pose bawaan).
"""
import numpy as np
from olah_mesh import TULANG, IDX, INDUK, EKSTRA

rad = np.radians
X = np.array([1.0,0,0]); Y = np.array([0,1.0,0]); Z = np.array([0,0,1.0])
def V(*a): return np.array(a, float)
def nrm(v):
    v = np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
def Rx(d): c,s=np.cos(rad(d)),np.sin(rad(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d): c,s=np.cos(rad(d)),np.sin(rad(d)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d): c,s=np.cos(rad(d)),np.sin(rad(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Rs(k,d):
    k=nrm(k); a=rad(d); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def rot_min(a,b):
    """rotasi terpendek a -> b"""
    a,b=nrm(a),nrm(b); c=np.cross(a,b); s=np.linalg.norm(c); d=a@b
    if s<1e-8:
        if d>0: return np.eye(3)
        t=np.cross(a,X if abs(a[0])<0.9 else Y); return Rs(t,180)
    return Rs(c,np.degrees(np.arctan2(s,d)))
def basis(a,b):
    a=nrm(a); b=np.asarray(b,float); b=nrm(b-a*(a@b)); return np.stack([a,b,np.cross(a,b)],1)
def peta(a0,b0,a1,b1): return basis(a1,b1)@basis(a0,b0).T
def sumbu_sudut(R):
    c=np.clip((np.trace(R)-1)/2,-1,1); a=np.arccos(c)
    if a<1e-6: return X,0.0
    if a>np.pi-1e-4:
        w,v=np.linalg.eigh((R+R.T)/2); return v[:,-1],180.0
    k=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(a)); return k,np.degrees(a)
def slerp(A,B,t):
    k,a=sumbu_sudut(A.T@B); return A@Rs(k,a*t)
def puntir(R,k):
    """sudut puntir R di sekitar sumbu k (derajat)"""
    q=kuat(R); s=q[:3]@nrm(k); a=2*np.degrees(np.arctan2(s,q[3])); return (a+180)%360-180
def kuat(R):
    """matriks -> kuaternion xyzw"""
    t=np.trace(R)
    if t>0:
        s=np.sqrt(t+1)*2; q=[(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3
        s=np.sqrt(max(R[i,i]-R[j,j]-R[k,k]+1,1e-12))*2; q=[0,0,0,0]; q[i]=s/4; q[j]=(R[j,i]+R[i,j])/s; q[k]=(R[k,i]+R[i,k])/s; q[3]=(R[k,j]-R[j,k])/s
    q=np.array(q); return q/np.linalg.norm(q)
def halus(u): u=np.clip(u,0,1); return u*u*(3-2*u)

SISI = {'L':1,'R':-1}

class Rangka:
    def __init__(s, nama):
        s.nama=nama; d=np.load(f'{nama}.npz'); s.d=d
        s.K=d['kepala']; s.P=d['pos'].astype(float); s.N=d['nor'].astype(float); s.bi=d['bi'].astype(int); s.bw=d['bw'].astype(float)
        s.asal=d['asal']; s.tulang=[str(x) for x in d['tulang']]; s.nB=len(s.tulang); s.induk=[IDX[INDUK[t]] if INDUK[t] else -1 for t in s.tulang]
        k=lambda t:s.K[IDX[t]]; s.k=k
        # titik unik saja untuk hitung cepat
        _,s.uv=np.unique(s.asal,return_index=True)
        s.uP=s.P[s.uv]; s.ubi=s.bi[s.uv]; s.ubw=s.bw[s.uv]
        s.dom=np.array([s.ubi[i][np.argmax(s.ubw[i])] for i in range(len(s.uv))])
        s.L={}
        for c,t in SISI.items():
            e=type('E',(),{})(); s.L[c]=e
            up,fo,ha=k(f'{c} UpperArm'),k(f'{c} Forearm'),k(f'{c} Hand')
            e.u,e.l1=nrm(fo-up),np.linalg.norm(fo-up); e.f,e.l2=nrm(ha-fo),np.linalg.norm(ha-fo)
            e.eng=nrm(np.cross(e.u,e.f)); e.eng=nrm(e.eng-e.u*(e.eng@e.u)); e.engf=nrm(e.eng-e.f*(e.eng@e.f))
            kn=[k(f'{c} Finger{j}') for j in range(5)]
            e.jari=nrm((kn[1]+kn[2]+kn[3])/3-ha); lintang=kn[1]-kn[4]; e.telapak=nrm(np.cross(e.jari,lintang))*t; e.lintang=nrm(np.cross(e.telapak,e.jari))
            th,ca,fe,to=k(f'{c} Thigh'),k(f'{c} Calf'),k(f'{c} Foot'),k(f'{c} Toe0')
            e.t,e.l3=nrm(ca-th),np.linalg.norm(ca-th); e.c,e.l4=nrm(fe-ca),np.linalg.norm(fe-ca)
            e.lut=nrm(Y-e.t*(Y@e.t)); e.lutc=nrm(Y-e.c*(Y@e.c))
        # telapak kaki: tinggi sol
        kaki=[i for i in range(len(s.uv)) if s.tulang[s.dom[i]].endswith(('Foot','Toe0'))]
        s.sol=s.uP[kaki][:,2].min(); s.tumit=k('L Foot')[2]-s.sol; s.bola=k('L Toe0')[2]-s.sol
        s.tinggi=s.P[:,2].max()-s.sol
        s.pinggul=-s.sol            # tinggi panggul saat berdiri
        s.S=s.tinggi/175.0
        s.bahu=k('L UpperArm').copy()
        s.lengan=s.L['L'].l1+s.L['L'].l2
        s._tangan={}
        for bt in ('datar','kepal','genggam','rileks'):
            s._tangan[bt]={c:s._bentuk(c,bt) for c in 'LR'}
        # tebal telapak tangan saat rata di lantai: titik terendah tangan relatif pergelangan
        s.telapak={}
        for c in 'LR':
            R=s.R_tangan(c,X,-Z); Rg=s._tangan['datar'][c]; m=np.inf
            for i in range(len(s.uv)):
                n=s.tulang[s.dom[i]]
                if n==f'{c} Hand' or n.startswith(f'{c} Finger'):
                    p=np.zeros(3)
                    for b,w in zip(s.ubi[i],s.ubw[i]):
                        if w==0: continue
                        nb=s.tulang[b]; p+=w*s._titik_tangan(c,nb,s.uP[i],Rg,R)
                    m=min(m,p[2])
            s.telapak[c]=-m
        s.hp=max(s.telapak.values())
    # ── tangan ──
    def _titik_tangan(s,c,nb,p,Rg,R):
        H=s.k(f'{c} Hand')
        if not nb.startswith(f'{c} Finger'): return R@(p-H)
        j=nb[8]; rantai=[f'{c} Finger{j}',f'{c} Finger{j}1',f'{c} Finger{j}2']; pos=s.k(rantai[0])-H; Rl=np.eye(3)
        for r in rantai:
            if r!=rantai[0]: pos=pos+Rl@(s.k(r)-s.k(sebelum))
            Rl=Rg[r]; sebelum=r
            if r==nb: break
        return R@(pos+Rl@(p-s.k(nb)))
    def _bentuk(s,c,bentuk):
        """rotasi jari relatif terhadap tangan (kumulatif)"""
        e=s.L[c]; out={}
        for j in range(5):
            r=[f'{c} Finger{j}',f'{c} Finger{j}1',f'{c} Finger{j}2']; p=[s.k(q) for q in r]
            d=[nrm(p[1]-p[0]),nrm(p[2]-p[1]),nrm(p[2]-p[1])]
            if bentuk=='rileks': out.update({q:np.eye(3) for q in r}); continue
            if bentuk=='datar':
                for q,dd in zip(r,d):
                    t=dd-e.telapak*(dd@e.telapak)
                    if j==0: t=nrm(t)*1.0+e.lintang*0.35
                    else: t=nrm(t)*0.35+e.jari*0.8+e.lintang*(0.10*(2-j))
                    out[q]=rot_min(dd,nrm(t)-e.telapak*(-0.03 if j else 0.05))
                continue
            # kepal / genggam: tekuk mengelilingi sumbu buku jari
            sud=[72,95,55] if bentuk=='kepal' else [55,70,45]
            sumbu=np.cross(e.jari,e.telapak)      # memutar jari -> arah telapak
            if j==0:
                k1=nrm(e.telapak*0.75+e.jari*0.25); tuju=[nrm(e.telapak*0.55+e.jari*0.72-e.lintang*0.15),nrm(e.telapak*0.45+e.jari*0.35-e.lintang*0.85),nrm(e.telapak*0.10+e.jari*0.05-e.lintang*1.0)]
                if bentuk=='genggam': tuju=[nrm(e.telapak*0.75+e.jari*0.6),nrm(e.telapak*0.75+e.jari*0.25-e.lintang*0.45),nrm(e.telapak*0.45-e.lintang*0.85)]
                for q,dd,t in zip(r,d,tuju): out[q]=rot_min(dd,t)
            else:
                a=0; 
                for q,dd,sd in zip(r,d,sud):
                    a+=sd; lurus=nrm(e.jari+e.lintang*0.05*(2-j)); t=Rs(sumbu,a)@lurus; out[q]=rot_min(dd,lurus); out[q]=Rs(sumbu,a)@out[q]
        return out
    def R_tangan(s,c,jari,telapak):
        """rotasi global tangan supaya jari mengarah ke `jari` dan telapak menghadap `telapak`"""
        e=s.L[c]; return peta(e.jari,e.telapak,jari,telapak)
    # ── pemecah ──
    def pecah(s,p):
        """
        p: dict
          pel (3,), Rp, Rd (dada), Rk (kepala)
          lengan: {c: {'ik':target,'kutub':arah siku} | {'u':arah,'f':arah,'eng':sumbu}, 'tangan':R|None|('puntir',deg), 'jari':[(bentuk,bobot)..]}
          kaki:   {c: {'ik':pergelangan,'kutub':arah lutut} | {'t','c','eng'}, 'telapak':R, 'jari':R|None}
        """
        R=np.zeros((s.nB,3,3)); T=np.zeros((s.nB,3)); k=s.k
        def taruh(n,Rg,ind=None):
            i=IDX[n]; R[i]=Rg; pi=s.induk[i]
            T[i]=p['pel'] if pi<0 else T[pi]+R[pi]@(s.K[i]-s.K[pi])
        Rp,Rd,Rk=p['Rp'],p['Rd'],p['Rk']
        taruh('Pelvis',Rp); taruh('Spine',slerp(Rp,Rd,0.30)); taruh('Spine1',slerp(Rp,Rd,0.68)); taruh('Spine2',Rd); taruh('Neck',slerp(Rd,Rk,0.5)); taruh('Head',Rk)
        for q in ['Kuncir1','Kuncir2']+s.tulang[len(TULANG):]: taruh(q,Rk)
        for c,t in SISI.items():
            e=s.L[c]; a=p['lengan'][c]; Rc=Rd
            for _ in range(3):
                taruh(f'{c} Clavicle',Rc); S=T[IDX[f'{c} Clavicle']]+Rc@(k(f'{c} UpperArm')-k(f'{c} Clavicle'))
                if 'ik' in a:
                    W=np.asarray(a['ik'],float); D=W-S; L=np.linalg.norm(D); m=(e.l1+e.l2)*0.9995; dh=D/max(L,1e-6); L=np.clip(L,abs(e.l1-e.l2)+0.5,m)
                    q=np.asarray(a['kutub'],float); q=nrm(q-dh*(q@dh)); ca=(e.l1**2+L*L-e.l2**2)/(2*e.l1*L); ca=np.clip(ca,-1,1); sa=np.sqrt(1-ca*ca)
                    U=dh*ca+q*sa; E=S+U*e.l1; F=nrm(S+dh*L-E); eng=np.cross(q,dh)
                else:
                    U,F=nrm(a['u']),nrm(a['f']); eng=np.asarray(a['eng'],float)
                Uc=Rd.T@U; ax,an=sumbu_sudut(rot_min(e.u,Uc)); naik=a.get('bahu',0.24)
                Rc=Rd@Rs(ax,min(an*naik,26.0))
                if 'angkat' in a: Rc=Rc@Rx(a['angkat']*t)
            taruh(f'{c} Clavicle',Rc)
            eng=eng-U*(eng@U); eng=nrm(eng); engf=nrm(eng-F*(eng@F))
            Ru=peta(e.u,e.eng,U,eng); Rf=peta(e.f,e.engf,F,engf)
            ayun=rot_min(Rc@e.u,U)@Rc; tw=puntir(ayun.T@Ru,e.u); taruh(f'{c} UpperArmA',ayun@Rs(e.u,tw*0.40)); taruh(f'{c} UpperArm',Ru)
            h=a.get('tangan'); 
            if h is None: Rh=Rf
            elif isinstance(h,tuple): Rh=Rf@Rs(e.f,h[1])
            else: Rh=h
            tf=puntir(Rf.T@Rh,e.f); taruh(f'{c} Forearm',Rf@Rs(e.f,tf*0.12)); 
            taruh(f'{c} ForearmT',Rf@Rs(e.f,tf*0.78)); taruh(f'{c} Hand',Rh)
            jr=a.get('jari',[('rileks',1.0)])
            for j in range(5):
                for q in (f'{c} Finger{j}',f'{c} Finger{j}1',f'{c} Finger{j}2'):
                    A=s._tangan[jr[0][0]][c][q]
                    if len(jr)>1: A=slerp(A,s._tangan[jr[1][0]][c][q],jr[1][1])
                    taruh(q,Rh@A)
            # kaki
            b=p['kaki'][c]; H=T[0]+Rp@k(f'{c} Thigh')
            if 'ik' in b:
                W=np.asarray(b['ik'],float); D=W-H; L=np.linalg.norm(D); dh=D/max(L,1e-6); L=np.clip(L,abs(e.l3-e.l4)+0.5,(e.l3+e.l4)*0.9998)
                q=np.asarray(b['kutub'],float); q=nrm(q-dh*(q@dh)); ca=np.clip((e.l3**2+L*L-e.l4**2)/(2*e.l3*L),-1,1); sa=np.sqrt(1-ca*ca)
                U=dh*ca+q*sa; E=H+U*e.l3; F=nrm(H+dh*L-E); eng=np.cross(q,dh)
            else: U,F=nrm(b['t']),nrm(b['c']); eng=np.asarray(b['eng'],float)
            eng=nrm(eng-U*(eng@U)); engf=nrm(eng-F*(eng@F)); Rt=peta(e.t,e.lut,U,eng); Rc2=peta(e.c,e.lutc,F,engf)
            ayun=rot_min(Rp@e.t,U)@Rp; tw=puntir(ayun.T@Rt,e.t); taruh(f'{c} ThighA',ayun@Rs(e.t,tw*0.45)); taruh(f'{c} Thigh',Rt); taruh(f'{c} Calf',Rc2)
            f=b.get('telapak'); 
            if f is None: Rf2=Rc2
            elif isinstance(f,tuple): Rf2=Rc2@Ry(f[1])      # f[1] derajat: + = ujung kaki turun (menjinjit)
            else: Rf2=f
            taruh(f'{c} Foot',Rf2); taruh(f'{c} Toe0',b['jari'] if b.get('jari') is not None else Rf2)
        return R,T
    def kulit(s,R,T,semua=False):
        P,bi,bw=(s.P,s.bi,s.bw) if semua else (s.uP,s.ubi,s.ubw)
        A=R; t=T-np.einsum('bij,bj->bi',R,s.K); out=np.zeros_like(P)
        for j in range(4):
            b=bi[:,j]; out+=bw[:,j:j+1]*(np.einsum('nij,nj->ni',A[b],P)+t[b])
        return out
