"""Tentukan kelompok otot tiap titik mesh (dari letak & arah permukaan pada pose bawaan)."""
import numpy as np
from olah_mesh import IDX, halus

OTOT = ['-','dada','bahu','bisep','trisep','lengan_bawah','perut','oblik','punggung_atas','punggung_bawah',
        'bokong','paha_depan','paha_belakang','betis','leher','paha_dalam']
OID = {n:i for i,n in enumerate(OTOT)}

def jendela(x,a,b,c,d):
    """0 di luar a..d, 1 di b..c"""
    return halus(a,b,x)*(1-halus(c,d,x))

def hitung(nama):
    d = np.load(f'{nama}.npz'); P,N,K,W = d['pos'],d['nor'],d['kepala'],d['W']
    n = len(P); S = np.zeros((n,len(OTOT)))
    x,y,z = P.T; nx,ny,nz = N.T; ay = np.abs(y)
    k = lambda t: K[IDX[t]]
    zN = k('Neck')[2]; by = abs(k('L UpperArm')[1]); h = z/zN
    def bobot(*t): return W[:,[IDX[i] for i in t]].sum(1)
    bad = bobot('Pelvis','Spine','Spine1','Spine2','L Clavicle','R Clavicle','Neck')
    lengan = bobot('L UpperArmA','L UpperArm','R UpperArmA','R UpperArm')
    paha = bobot('L ThighA','L Thigh','R ThighA','R Thigh')
    nk = bobot('Head')
    # titik tengah depan-belakang badan pada tiap ketinggian
    tengah = np.interp(z, *zip(*[(zz, P[(np.abs(z-zz)<4)&(bad>0.8)&(ay<by*0.8)][:,0].mean() if ((np.abs(z-zz)<4)&(bad>0.8)&(ay<by*0.8)).any() else 0) for zz in np.linspace(-15,zN,24)]))
    dp = halus(-1.0,3.5,x-tengah)       # sisi depan
    bl = 1-halus(-3.5,1.0,x-tengah)     # sisi belakang
    B = np.clip(bad+0.6*lengan,0,1)*(1-nk)
    S[:,OID['dada']] = B*dp*jendela(h,0.50,0.60,0.80,0.90)*(1-halus(by*0.80,by*1.05,ay))*halus(-0.2,0.25,nx)
    S[:,OID['perut']] = bad*dp*jendela(h,0.00,0.08,0.50,0.58)*(1-halus(by*0.36,by*0.60,ay))*halus(0.0,0.4,nx)
    S[:,OID['oblik']] = bad*jendela(h,0.04,0.12,0.44,0.56)*halus(by*0.36,by*0.62,ay)*halus(-0.75,-0.2,nx)
    S[:,OID['punggung_atas']] = B*bl*jendela(h,0.42,0.56,0.90,1.02)*(1-halus(by*0.85,by*1.1,ay))*halus(0.25,-0.15,nx) if False else B*bl*jendela(h,0.42,0.56,0.90,1.02)*(1-halus(by*0.85,by*1.1,ay))*(1-halus(-0.15,0.25,nx))
    S[:,OID['punggung_bawah']] = bad*bl*jendela(h,0.06,0.14,0.42,0.56)*(1-halus(by*0.45,by*0.75,ay))*(1-halus(-0.3,0.2,nx))
    pg = np.clip(bobot('Pelvis','Spine')+paha,0,1)
    kaki_l = np.linalg.norm(k('L Calf')-k('L Thigh'))
    S[:,OID['bokong']] = pg*jendela(z/kaki_l,-0.42,-0.28,0.08,0.24)*(1-halus(-0.35,0.25,nx))*(1-halus(-4,1,x-k('L Thigh')[0]))
    S[:,OID['leher']] = np.clip(bobot('Neck')+0.5*bobot('L Clavicle','R Clavicle'),0,1)*jendela(h,0.88,0.98,1.25,1.35)*(1-halus(0.0,0.6,nx))*(1-nk)
    for s in 'LR':
        a,b,c = k(f'{s} UpperArm'),k(f'{s} Forearm'),k(f'{s} Hand')
        u=(b-a)/np.linalg.norm(b-a); pj=np.linalg.norm(b-a); f=(c-b)/np.linalg.norm(c-b)
        tekuk=f-u*(f@u); tekuk/=np.linalg.norm(tekuk)       # arah sisi depan lengan
        luar=np.array([0,1 if s=='L' else -1,1.0]); luar-=u*(luar@u); luar/=np.linalg.norm(luar)
        r=P-a; t=(r@u)/pj; q=r-np.outer(r@u,u); ql=np.linalg.norm(q,axis=1)+1e-6
        depan=(q@tekuk)/ql; kluar=(q@luar)/ql
        w=bobot(f'{s} UpperArmA',f'{s} UpperArm'); sisi=(y*(1 if s=='L' else -1)>0)
        ws=np.clip(w+0.9*W[:,IDX[f'{s} Clavicle']],0,1)*sisi
        S[:,OID['bahu']] += ws*jendela(t,-0.42,-0.22,0.24,0.50)*halus(-0.25,0.35,np.where(t<0,1.0,kluar*0.7+0.3))*halus(by*0.72,by*0.92,ay)
        S[:,OID['bisep']] += w*jendela(t,0.22,0.38,0.88,1.0)*halus(-0.05,0.45,depan)
        S[:,OID['trisep']] += w*jendela(t,0.16,0.32,0.90,1.02)*(1-halus(-0.45,0.05,depan))
        S[:,OID['lengan_bawah']] += bobot(f'{s} Forearm',f'{s} ForearmT')*jendela(((P-b)@f)/np.linalg.norm(c-b),0.0,0.12,0.75,0.95)
        a,b,c = k(f'{s} Thigh'),k(f'{s} Calf'),k(f'{s} Foot')
        u=(b-a)/np.linalg.norm(b-a); r=P-a; t=(r@u)/np.linalg.norm(b-a); q=r-np.outer(r@u,u); ql=np.linalg.norm(q,axis=1)+1e-6
        dpn=q[:,0]/ql; dlm=-q[:,1]/ql*(1 if s=='L' else -1)
        w=bobot(f'{s} ThighA',f'{s} Thigh')
        S[:,OID['paha_depan']] += w*jendela(t,0.02,0.18,0.90,1.02)*halus(-0.20,0.30,dpn)
        S[:,OID['paha_belakang']] += w*jendela(t,0.22,0.36,0.92,1.03)*(1-halus(-0.30,0.20,dpn))
        S[:,OID['paha_dalam']] += w*jendela(t,0.05,0.2,0.65,0.85)*halus(0.35,0.75,dlm)
        u=(c-b)/np.linalg.norm(c-b); r=P-b; t=(r@u)/np.linalg.norm(c-b); q=r-np.outer(r@u,u); ql=np.linalg.norm(q,axis=1)+1e-6
        S[:,OID['betis']] += W[:,IDX[f'{s} Calf']]*jendela(t,0.0,0.14,0.55,0.80)*(1-halus(-0.35,0.35,q[:,0]/ql))
    S=np.clip(S,0,1); S[:,0]=0
    o=np.argsort(-S,1)[:,:2]; w=np.take_along_axis(S,o,1); o[w<0.02]=0
    ot=np.c_[o[:,0],np.round(w[:,0]*255),o[:,1],np.round(w[:,1]*255)].astype('u1')
    dd=dict(d); dd['ot']=ot; np.savez_compressed(f'{nama}.npz',**dd)
    print(nama,{OTOT[i]:int((S[:,i]>0.5).sum()) for i in range(1,len(OTOT))})

if __name__=='__main__':
    hitung('f'); hitung('m')
