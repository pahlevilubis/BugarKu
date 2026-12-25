"""Fungsi bantu penyusun pose."""
from rangka import *
I=np.eye(3)
def dir2(sudut,c,luar=0):
    """arah pada bidang samping (0=depan, 90=atas, -90=bawah) dengan simpangan `luar` derajat ke arah sisi badan"""
    a,l=rad(sudut),rad(luar); return V(np.cos(a)*np.cos(l),SISI[c]*np.sin(l),np.sin(a)*np.cos(l))
def dirf(sudut,c,depan=0):
    """arah pada bidang depan: 0=samping luar, 90=atas, -90=bawah; `depan` derajat ke depan"""
    a,l=rad(sudut),rad(depan); return V(np.sin(l),SISI[c]*np.cos(a)*np.cos(l),np.sin(a)*np.cos(l))
def eng_lengan(U,F,cadangan):
    c=np.cross(nrm(U),nrm(F)); m=np.linalg.norm(c); k=halus((m-0.05)/0.3); v=nrm(cadangan)
    if m<1e-6: return v
    return nrm(c/m*k+v*(1-k)) if (c/m)@v>-0.2 else nrm(c/m*k+v*(1-k)*0.3)
def lengan_arah(U,F,c,eng=None,**kw):
    U,F=nrm(U),nrm(F); return dict(u=U,f=F,eng=eng_lengan(U,F,eng if eng is not None else -Y),**kw)
def kaki_arah(Tt,C,eng=None,**kw):
    Tt,C=nrm(Tt),nrm(C); c=np.cross(Tt,C); m=np.linalg.norm(c); d=nrm(eng) if eng is not None else Y
    return dict(t=Tt,c=C,eng=nrm(c/m) if m>0.12 and (c@d)>0 else d,**kw)
RILEKS=[('rileks',1.0)]; DATAR=[('datar',1.0)]; KEPAL=[('kepal',1.0)]; GENGGAM=[('genggam',1.0)]
def lengan_samping(r,c,luar=9,depan=-93,tekuk=12,Rd=I):
    """lengan menggantung rileks"""
    if r.nama=='n': luar+=5.5      # pinggul Naya lebih lebar dari bahunya
    U=Rd@dir2(depan,c,luar); F=Rd@dir2(depan+tekuk,c,luar*0.4); return lengan_arah(U,F,c,eng=Rd@V(0.12,-1,0.10*SISI[c]),jari=RILEKS)
def berdiri(r,pel=None,Rp=I,Rd=None,Rk=None,lebar=0.0,maju=(0,0),putar=6,turun=0.35):
    """pose berdiri; lebar = tambahan jarak tiap kaki ke luar (cm)"""
    P=dict(pel=V(0,0,r.pinggul-turun) if pel is None else np.asarray(pel,float),Rp=Rp,Rd=Rp if Rd is None else Rd); P['Rk']=P['Rd'] if Rk is None else Rk
    P['kaki']={}; P['lengan']={}
    for i,(c,t) in enumerate(SISI.items()):
        P['kaki'][c]=telapak_datar(r,c,maju[i],lebar,putar)
        P['lengan'][c]=lengan_samping(r,c,Rd=P['Rd'])
    return P
def telapak_datar(r,c,dx=0,dy=0,putar=6,naik=0,kutub=None):
    """telapak kaki rata di lantai; posisi relatif terhadap posisi berdiri"""
    t=SISI[c]; F=r.k(f'{c} Foot'); yaw=putar*t; R=Rz(yaw)
    return dict(ik=V(F[0]+dx,F[1]+dy*t,r.tumit+naik),kutub=V(1,0.10*t+np.sin(rad(yaw+8*t)),0) if kutub is None else kutub,telapak=R)
def jinjit(r,c,bola,psi,yaw=0,kutub=None):
    """bertumpu pada bola kaki. bola=(x,y) titik bola kaki di lantai, psi = derajat tumit terangkat"""
    F,B=r.k(f'{c} Foot'),r.k(f'{c} Toe0'); R=Rz(yaw)@Ry(psi); p=V(bola[0],bola[1],{'f':.35,'m':1.15,'n':.45}[r.nama]*min(1,max(psi,0)/20))+Rz(yaw)@V(0,0,B[2]-r.sol)+R@(F-B)
    return dict(ik=p,kutub=V(1,0,0) if kutub is None else kutub,telapak=R,jari=Rz(yaw)@Ry(min(psi*0.12,8)))
def telapak_tangan(r,c,x,y,yaw=0,z=0,kutub=None):
    """telapak tangan rata di permukaan setinggi z; yaw + = jari memutar ke dalam"""
    t=SISI[c]; a=rad(-yaw*t); R=r.R_tangan(c,V(np.cos(a),np.sin(a),0),-Z)
    return dict(ik=V(x,y*t,z+r.telapak[c]),kutub=V(-1,0.8*t,0.4) if kutub is None else kutub,tangan=R,jari=DATAR)
def kepala(Rd,angguk=0,miring=0,toleh=0): return Rd@Rz(toleh)@Rx(miring)@Ry(angguk)
def cermin(P):
    """tukar kiri-kanan"""
    M=np.diag([1.0,-1,1]); mv=lambda v:M@np.asarray(v,float); mr=lambda R:M@R@M
    Q=dict(pel=mv(P['pel']),Rp=mr(P['Rp']),Rd=mr(P['Rd']),Rk=mr(P['Rk']),lengan={},kaki={})
    for a,b in (('L','R'),('R','L')):
        for bag in ('lengan','kaki'):
            d=dict(P[bag][b])
            for k in ('ik','kutub','u','f','t','c'):
                if k in d: d[k]=mv(d[k])
            if 'eng' in d: d['eng']=-mv(d['eng'])
            for k in ('tangan','telapak','jari'):
                if k in d and isinstance(d[k],np.ndarray): d[k]=mr(d[k])
            Q[bag][a]=d
    return Q
