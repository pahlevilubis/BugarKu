"""47 gerakan BugarKu dalam 3D. Tiap gerakan: kunci (parameter + waktu) + fungsi penyusun pose."""
from dasar3d import *
from functools import lru_cache
G=[]
def gerak(id,kunci,kamera,**kw):
    def d(fn): G.append(dict(id=id,kunci=kunci,kamera=kamera,buat=fn,**kw)); return fn
    return d
def K(dur,tahan=0,**p): return dict(dur=dur,tahan=tahan,**p)
def cari(f,a,b,n=36):
    """akar f (naik/turun monoton) pada a..b"""
    fa=f(a)
    for _ in range(n):
        m=(a+b)/2; fm=f(m)
        if (fm>0)==(fa>0): a=m
        else: b=m
    return (a+b)/2
def konst(r):
    """ukuran kontak lantai per peraga"""
    if hasattr(r,'_k'): return r._k
    k=type('K',(),{})(); r._k=k; nm=[r.tulang[i] for i in r.dom]
    bad=np.array([n in('Pelvis','Spine','Spine1','Spine2') for n in nm]); kep=np.array([n in('Head',) for n in nm])
    k.telentang=-(r.uP[bad]@Ry(-90).T)[:,2].min(); k.tengkurap=-(r.uP[bad]@Ry(90).T)[:,2].min()
    k.punggung=-r.uP[bad][:,0].min()
    # jari-jari lutut & siku
    def radius(b1,b2,ti,arah_):
        p=r.k(b1); m=np.array([n in(b1,b2) for n in nm]); q=r.uP[m]-p; d=nrm(arah_); near=np.linalg.norm(q-np.outer(q@d,d),axis=1)<6
        return (q[near]@d).max()
    k.lutut=radius('R Calf','R Thigh',0,X); k.siku=max(3.6,min(5.2,radius('R Forearm','R UpperArm',0,-X)))
    k.siku+={'f':2.1,'m':2.4,'n':1.2}[r.nama]
    # sudut kepala saat telentang supaya belakang kepala menyentuh lantai
    def kh(a):
        Rk=Ry(-90+a); Rn=slerp(Ry(-90),Rk,0.5); nk=Ry(-90)@r.k('Neck'); hd=nk+Rn@(r.k('Head')-r.k('Neck')); return (hd+(r.uP[kep]-r.k('Head'))@Rk.T)[:,2].min()+k.telentang
    k.kep=cari(lambda a:kh(a)-0.3,-40,40)
    return k
def kepala_lantai(r,P,z=.3):
    """putar kepala (bidang samping) sampai belakang kepala menyentuh lantai"""
    if not hasattr(r,'_kep'): r._kep=np.array([r.tulang[i]=='Head' for i in r.dom])
    Rp,Rd=P['Rp'],P['Rd']; k=r.k; T=P['pel']; urut=[('Pelvis','Spine',Rp),('Spine','Spine1',slerp(Rp,Rd,.30)),('Spine1','Spine2',slerp(Rp,Rd,.68)),('Spine2','Neck',Rd)]
    for a,b,R in urut: T=T+R@(k(b)-k(a))
    q=r.uP[r._kep]-k('Head')
    def h(a): Rk=Ry(-90+a); return (T+slerp(Rd,Rk,.5)@(k('Head')-k('Neck'))+q@Rk.T)[:,2].min()-z
    return Ry(-90+cari(h,-45,75))
def shoulder(r): return V(r.bahu[0],0,r.bahu[2])
# ───────── badan lurus bertumpu jari kaki / lutut ─────────
def lurus(r,hs,naik_kaki=0.0,kpsi=0.92):
    """badan lurus dari bola kaki (x=0) ke bahu setinggi hs"""
    F=r.k('L Foot'); F0=V(F[0],0,F[2])
    def h(phi):
        an=jinjit(r,'L',(0,0),phi*kpsi)['ik']; an=V(an[0],0,an[2]); return (an+Ry(phi)@(shoulder(r)-F0))[2]-hs
    phi=cari(h,20,100); an=jinjit(r,'L',(0,0),phi*kpsi)['ik']; an=V(an[0],0,an[2]); R=Ry(phi); pel=an-R@F0
    return phi,phi*kpsi,pel,R,pel+R@shoulder(r)
def lurus_lutut(r,hs):
    k=konst(r); L=r.k('L Calf'); L0=V(L[0],0,L[2]); lt=V(0,0,k.lutut)
    phi=cari(lambda p:(lt+Ry(p)@(shoulder(r)-L0))[2]-hs,20,110); R=Ry(phi); pel=lt-R@L0; return phi,pel,R,pel+R@shoulder(r)
def plank_tinggi(r): return r.lengan*0.997+r.hp
def simpan(r,k,f):
    if not hasattr(r,'_c'): r._c={}
    if k not in r._c: r._c[k]=f()
    return r._c[k]
def kaki_jinjit(r,psi,lebar=0.75):
    y=r.k('L Toe0')[1]*lebar; return {c:jinjit(r,c,(0,y*t),psi) for c,t in SISI.items()}
def kaki_buntut(r,c,naik=0,luar=0):
    """tungkai bawah terbaring ke belakang (merangkak/berlutut)"""
    return dir2(180-naik,c,luar)

@gerak('push_up',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-62,13),matras=True,alas=.8)
def _(r,P,yaw=-8,maju=-1.0,ly=7.5,siku=.75):
    d=float(P['d']); a=plank_tinggi(r); hs=a+(15.8*r.S-a)*d; phi,psi,pel,R,S=lurus(r,hs); x0=simpan(r,'pu',lambda:lurus(r,a)[4][0])
    return dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(-10),kaki=kaki_jinjit(r,psi),lengan={c:telapak_tangan(r,c,x0+maju,r.bahu[1]+ly,yaw=yaw,kutub=V(-1,siku*t,.5)) for c,t in SISI.items()})
push_up=G[-1]['buat']
@gerak('push_up_lutut',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-62,13),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); a=plank_tinggi(r); hs=a+({'f':18.0,'m':20.5,'n':18.0}[r.nama]-a)*d; phi,pel,R,S=lurus_lutut(r,hs); x0=simpan(r,'pl',lambda:lurus_lutut(r,a)[3][0])
    kk={c:kaki_arah(R@r.L[c].t,dir2(152,c,-3),telapak=('p',38)) for c in 'LR'}
    return dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(-10),kaki=kk,lengan={c:telapak_tangan(r,c,x0-1,r.bahu[1]+7.5,yaw=-8,kutub=V(-1,.75*t,.5)) for c,t in SISI.items()})
def _dinding(r):
    def h():
        R=Ry(13); an=r.k('L Foot'); pel=V(an[0],0,r.tumit)-R@V(an[0],0,an[2]); S=pel+R@shoulder(r); return S[0]+r.lengan*.985+r.hp,S[2]-4
    return simpan(r,'dd',h)
@gerak('push_up_dinding',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-116,9),benda=lambda r:[dict(mesh=2,t=(_dinding(r)[0],0,0))])
def _(r,P):
    d=float(P['d']); xw,zt=_dinding(r); an=r.k('L Foot'); an0=V(an[0],0,r.tumit)
    x1=xw-17*r.S; phi1=cari(lambda p:(an0+Ry(p)@(shoulder(r)-V(an[0],0,an[2])))[0]-x1,5,60); phi=13+(phi1-13)*d; R=Ry(phi); pel=an0-R@V(an[0],0,an[2])
    P_=dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(-6),kaki={c:telapak_datar(r,c,0,0,4) for c in 'LR'},lengan={})
    for c,t in SISI.items():
        P_['kaki'][c]['kutub']=V(1,0,.3)
        P_['lengan'][c]=dict(ik=V(xw-r.telapak[c],(r.bahu[1]+5)*t,zt),kutub=V(-.6,.75*t,-1),tangan=r.R_tangan(c,V(0,.12*-t,1),X),jari=DATAR)
    return P_
TK=45.0   # tinggi dudukan kursi
def _inc(r): return simpan(r,'ic',lambda:lurus(r,TK+plank_tinggi(r))[4][0])
@gerak('incline_push_up',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-62,11),benda=lambda r:[dict(mesh=4,t=(_inc(r)+9,0,0))])
def _(r,P):
    d=float(P['d']); a=TK+plank_tinggi(r); hs=a+(TK+15.5*r.S-a)*d; phi,psi,pel,R,S=lurus(r,hs); x0=_inc(r)
    return dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(-10),kaki=kaki_jinjit(r,psi),lengan={c:telapak_tangan(r,c,x0-2,16.5,yaw=4,z=TK,kutub=V(-1,.9*t,.4)) for c,t in SISI.items()})
def _pike(r):
    def h():
        an=jinjit(r,'L',(0,0),42)['ik']; an=V(an[0],0,an[2]); Lk=(r.L['L'].l3+r.L['L'].l4)*.992; H=0
        a1,a2=(53,-58) if r.nama=='n' else (42,-47)
        def susun(q):
            hip=an+Lk*V(np.cos(rad(q)),0,np.sin(rad(q))); R=Ry(90+a1); S=hip+R@shoulder(r); return hip,R,S,S+r.lengan*.992*V(np.cos(rad(a2)),0,np.sin(rad(a2)))
        q=cari(lambda q:susun(q)[3][2]-r.hp,35,88); hip,R,S,T=susun(q); return an,Lk,hip,S,T
    return simpan(r,'pk',h)
@gerak('pike_push_up',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-66,10),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); an,Lk,hip0,S0,T0=_pike(r); S1=V(T0[0]-7,0,(36.5 if r.nama=='n' else 30.5)*r.S); S=S0+(S1-S0)*d
    phi=cari(lambda p:np.linalg.norm(S-Ry(p)@shoulder(r)-an)-Lk,100,175); 
    f=[(p,abs(np.linalg.norm(S-Ry(p)@shoulder(r)-an)-Lk)) for p in np.linspace(105,170,261)]; phi=min(f,key=lambda q:q[1])[0]
    R=Ry(phi); pel=S-R@shoulder(r)
    return dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(18+6*d),kaki=kaki_jinjit(r,42,.9),lengan={c:telapak_tangan(r,c,T0[0],r.bahu[1]+5,yaw=-4,kutub=V(-.5,.9*t,.5)) for c,t in SISI.items()})
@gerak('putar_lengan',[K(2.3,.05,a=270),K(2.3,.05,a=-90)],(-48,7),fps=20)   # sekali putar ke depan, sekali ke belakang
def _(r,P):
    a=float(P['a']); P_=berdiri(r,lebar=4)
    for c in 'LR':
        b=np.clip(np.sin(rad((a-60)*.72)),0,1) if a>60 else 0; l=12+30*b; U=dir2(a,c,l); F=dir2(a+7,c,l*.9)
        P_['lengan'][c]=lengan_arah(U,F,c,eng=V(0,-1,0),jari=RILEKS,tangan=('p',0))
    return P_
# ───────── LENGAN ─────────
@gerak('dips_kursi',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-52,9),benda=lambda r:[dict(mesh=1,t=(0,0,0))])
def _(r,P):
    d=float(P['d']); xh=14.0; px=21+konst(r).punggung+2.0; z0=TK+r.hp+np.sqrt((r.lengan*.992)**2-(px+r.bahu[0]-3-xh)**2)-r.bahu[2]; pz=z0-23*r.S*d
    R=Ry(-2+8*d); P_=dict(pel=V(px-1+2*d,0,pz),Rp=R,Rd=R,Rk=R@Ry(-2-4*d),kaki={},lengan={})
    for c,t in SISI.items():
        P_['kaki'][c]=telapak_datar(r,c,0,1,8); P_['kaki'][c]['ik']=V(px+r.L[c].l3*1.06,r.k(f'{c} Foot')[1],r.tumit); P_['kaki'][c]['kutub']=V(.5,.1*t,1)
        q=telapak_tangan(r,c,xh,18.5,yaw=0,z=TK,kutub=V(-1,.22*t,.1)); q['jari']=[('datar',1),('genggam',.45)]; P_['lengan'][c]=q
    return P_
@gerak('push_up_diamond',[K(.9,.2,d=0),K(1.1,.2,d=1)],(-58,15),matras=True,alas=.8)
def _(r,P): return push_up(r,dict(d=float(P['d'])*.93),yaw=42,maju=-7,ly=9.0-r.bahu[1],siku=.55)
def _siku(r): return r.L['L'].l1*.995+konst(r).siku
@gerak('plank_naik_turun',[K(.7,.15,k=0,l=0,g=0),K(.6,0,k=1,l=0,g=.5),K(.6,.15,k=1,l=1,g=1),K(.6,0,k=0,l=1,g=.5)],(-60,13),matras=True,alas=.8)
def _(r,P):
    kn,kr,g=float(P['k']),float(P['l']),float(P['g']); z0=_siku(r); z1=plank_tinggi(r); phi,psi,pel,R,S=lurus(r,z0+(z1-z0)*g)
    x0=simpan(r,'pn',lambda:lurus(r,z0)[4][0]); mir=(kr-kn)*7; Rb=R@Rs(Z,0); Rd=Rx(mir)@R; P_=dict(pel=pel,Rp=Rx(mir*.5)@R,Rd=Rd,Rk=Rd@Ry(-10),kaki=kaki_jinjit(r,psi,1.1),lengan={})
    for c,t,q in (('R',-1,kn),('L',1,kr)):
        lo=V(x0+r.L[c].l2*.995-1,(r.bahu[1]-3)*t,5.0); hi=V(x0+3,(r.bahu[1]+5)*t,r.telapak[c]); W=lo+(hi-lo)*q+V(0,0,5*np.sin(np.pi*q))
        Rl=r.R_tangan(c,V(1,-.12*t,-.02),V(.0,-.25*t,-1)); Rh=r.R_tangan(c,V(1,0,0),-Z); P_['lengan'][c]=dict(ik=W,kutub=V(-1,.35*t,-.9+1.1*q),tangan=slerp(Rl,Rh,q),jari=[('kepal',1),('datar',q)])
    return P_
def _botol(r,c):
    e=r.L[c]; H=r.k(f'{c} Hand'); return dict(mesh=3,tulang=f'{c} Hand',R=basis(e.lintang,e.telapak)@np.array([[0,1,0],[1,0,0],[0,0,-1.0]]),t=H+e.jari*8.6+e.telapak*3.4)
@gerak('curl_botol',[K(1.0,.1,a=0),K(.9,.2,a=1)],(-42,7),benda=lambda r:[_botol(r,c) for c in 'LR'])
def _(r,P):
    a=float(P['a']); P_=berdiri(r,lebar=3)
    for c,t in SISI.items():
        U=dir2(-92+5*a,c,11); F=dir2(-80+142*a,c,8-4*a); e=nrm(V(.0,-1,.10*t)); q=lengan_arah(U,F,c,eng=e,jari=GENGGAM); pn=np.cross(nrm(np.cross(U,F)) if a>.12 else e,nrm(F)); pn=nrm(np.cross(e,nrm(F)))
        q['tangan']=r.R_tangan(c,nrm(F),pn); P_['lengan'][c]=q
    return P_
@gerak('tinju',[K(.25,0,k=0,l=0),K(.22,.04,k=1,l=0),K(.24,0,k=0,l=0),K(.22,.04,k=0,l=1)],(-46,7),fps=30)
def _(r,P):
    kn,kr=float(P['k']),float(P['l']); yw=-14+36*kn-10*kr; Rd=Rz(yw)@Ry(6); Rp=Rz(-12+16*kn-4*kr)
    P_=berdiri(r,pel=V(1+2*(kn+kr),0,r.pinggul-6),Rp=Rp,Rd=Rd,Rk=Rz(-3)@Ry(5)); y=r.k('L Foot')[1]
    P_['kaki']['L']=dict(telapak_datar(r,'L',23,1,-4),kutub=V(1,.1,0)); P_['kaki']['R']=dict(jinjit(r,'R',(r.k('R Toe0')[0]-25,-y-5),14+14*kn,-28),kutub=V(1,-.35,0))
    neck=P_['pel']+Rd@V(0,0,r.bahu[2])
    for c,t,q in (('R',-1,kn),('L',1,kr)):
        S=P_['pel']+Rd@V(r.bahu[0],r.bahu[1]*t,r.bahu[2]); g=neck+Rz(-3)@V(19 if c=='R' else 25,7.5*t,7); ex=V(S[0],0,S[2])+V(r.lengan*.985,2.5*t,3); W=g+(ex-g)*q
        P_['lengan'][c]=dict(ik=W,kutub=V(-.2,.62*t,-1),tangan=('p',t*(8+62*q)),jari=KEPAL,bahu=.24+.1*q)
    return P_
# ───────── PUNGGUNG ─────────
def tengkurap(r,Rd=None,Rp=None,angk=(0,0),pl=68,buka=2):
    k=konst(r); Rp=Ry(90) if Rp is None else Rp
    return dict(pel=V(0,0,k.tengkurap),Rp=Rp,Rd=Rp if Rd is None else Rd,Rk=Rp if Rd is None else Rd,lengan={},kaki={c:kaki_arah(dir2(180-angk[0],c,buka),dir2(180-angk[1],c,buka),telapak=('p',pl)) for c in 'LR'})
@gerak('superman',[K(.9,.2,d=0),K(.9,1.2,d=1)],(-60,12),matras=True,alas=.8,tempel=True)
def _(r,P):
    d=float(P['d']); Rd=Ry(90-20*d); P_=tengkurap(r,Rd,Ry(90-2*d),(9*d,13*d)); P_['Rk']=Rd@Ry(-14-4*d)
    for c,t in SISI.items():
        U=dir2(1+20*d,c,13); F=dir2(-1+18*d,c,6); P_['lengan'][c]=lengan_arah(U,F,c,eng=V(0,-.4*1,1*t),tangan=r.R_tangan(c,dir2(-1+16*d,c,4),V(0,-.25*t,-1)),jari=DATAR)
    return P_
def merangkak(r,Rk=-14):
    k=konst(r); hz=k.lutut+r.L['L'].l3*.998; sz=plank_tinggi(r); phi=cari(lambda p:(Ry(p)@shoulder(r))[2]+hz-sz,70,120); R=Ry(phi); pel=V(0,0,hz); S=pel+R@shoulder(r)
    P=dict(pel=pel,Rp=R,Rd=R,Rk=R@Ry(Rk),lengan={},kaki={}); y=r.k('L Calf')[1]
    for c,t in SISI.items():
        P['kaki'][c]=kaki_arah(V(-.02,0,-1),dir2(181.5,c,-1),telapak=('p',66)); P['lengan'][c]=telapak_tangan(r,c,S[0]-1,r.bahu[1]+1,yaw=0,kutub=V(-1,.3*t,.2))
    P['S']=S; return P
def campur_arah(A,B,s): 
    A,B=nrm(A),nrm(B); return rot_min(A,B) if s>=1 else Rs(*_as(rot_min(A,B),s))
def _as(R,s): k,a=sumbu_sudut(R); return k,a*s
def belok(A,B,s):
    """arah antara A dan B (busur)"""
    k,a=sumbu_sudut(rot_min(A,B)); return Rs(k,a*s)@nrm(A)
@gerak('bird_dog',[K(.8,0,q=0),K(1.0,.8,q=1),K(.8,0,q=0),K(1.0,.8,q=-1)],(-60,12),matras=True,alas=.8)
def _(r,P):
    q=float(P['q']); P_=merangkak(r); s=abs(q); R=P_['Rp']
    if s>1e-3:
        cl,ck=('R','L') if q>0 else ('L','R'); t=SISI[cl]
        R0,T0=r.pecah(P_); gR=lambda n:R0[IDX[n]]
        U0=gR(f'{cl} UpperArm')@r.L[cl].u; F0=gR(f'{cl} Forearm')@r.L[cl].f; U=belok(U0,dir2(6,cl,6),s); F=belok(F0,dir2(3,cl,1),s); Rh=slerp(P_['lengan'][cl]['tangan'],r.R_tangan(cl,dir2(3,cl,0),V(0,-t,0)),s)
        P_['lengan'][cl]=lengan_arah(U,F,cl,eng=belok(V(0,-1,0),V(0,-.3,.95*t),0.0),tangan=Rh,jari=DATAR)
        T=belok(V(-.02,0,-1),dir2(176,ck,1),s); C=belok(dir2(181.5,ck,-1),dir2(176,ck,1),s); P_['kaki'][ck]=kaki_arah(T,C,telapak=('p',66-52*s))
        P_['Rk']=R@Ry(-16)
    return P_
def tangan_kepala(r,Rk,Td,c,maju=0,siku=(.15,1,.12),naik=2):
    """telapak di belakang/samping kepala, siku terbuka. Rk: rotasi kepala, Td: posisi pangkal kepala"""
    t=SISI[c]; H=r.k('Head'); pusat=Td+Rk@V(1.5+0.0,0,10.0); W=pusat+Rk@V(-5.5+maju,11.5*t,naik-3); 
    return dict(ik=W,kutub=Rk@V(siku[0],siku[1]*t,siku[2]),tangan=r.R_tangan(c,Rk@V(-.62,-.62*t,.48),Rk@V(.75,-.62*t,.1)),jari=[('datar',1),('rileks',.6)])
def posisi_kepala(r,pel,Rp,Rd,Rk):
    k=r.k; T=pel; urut=[('Pelvis','Spine',Rp),('Spine','Spine1',slerp(Rp,Rd,.30)),('Spine1','Spine2',slerp(Rp,Rd,.68)),('Spine2','Neck',Rd),('Neck','Head',slerp(Rd,Rk,.5))]
    for a,b,R in urut: T=T+R@(k(b)-k(a))
    return T
@gerak('good_morning',[K(1.0,.1,d=0),K(1.1,.3,d=1)],(-62,8))
def _(r,P):
    d=float(P['d']); an=r.k('L Foot'); lt=V(an[0],0,r.tumit)+dir2(90-4*d-1,'L')*r.L['L'].l4; pg=lt+dir2(90+22*d+1,'L')*r.L['L'].l3; Rp=Ry(66*d); Rd=Ry(70*d); Rk=Ry(52*d)
    P_=berdiri(r,pel=V(pg[0],0,pg[2]),Rp=Rp,Rd=Rd,Rk=Rk,lebar=2); Th=posisi_kepala(r,P_['pel'],Rp,Rd,Rk)
    for c in 'LR': P_['lengan'][c]=tangan_kepala(r,Rk,Th,c)
    return P_
# ───────── PERUT ─────────
def telentang(r,angkat=0,kep=None):
    """angkat = derajat bahu terangkat dari lantai"""
    k=konst(r); Rp=Ry(-90); Rd=Ry(-90+angkat); Rk=Ry(-90+angkat+(k.kep if kep is None else kep)); return dict(pel=V(0,0,k.telentang),Rp=Rp,Rd=Rd,Rk=Rk,lengan={},kaki={})
def lutut_tekuk(r,x=None,lebar=0):
    x=r.L['L'].l3*.98 if x is None else x; o={}
    for c,t in SISI.items(): o[c]=dict(ik=V(x,(r.k('L Thigh')[1]+1+lebar)*t,r.tumit),kutub=V(.3,.06*t,1),telapak=Rz(3*t))
    return o
def tangan_lantai(r,P,c,luar=16):
    """lengan lurus di samping badan, telapak menempel lantai (telentang)"""
    t=SISI[c]; Rd=P['Rd']; S=P['pel']+P['Rp']@V(r.bahu[0]*0,0,0)+Rd@V(r.bahu[0],r.bahu[1]*t,r.bahu[2]); return dict(ik=V(S[0]+r.lengan*.965,S[1]+(5+luar*.2)*t,r.telapak[c]),kutub=V(0,1*t,.35),tangan=r.R_tangan(c,V(1,0,0),-Z),jari=DATAR)
@gerak('crunch',[K(.9,.1,d=0),K(.8,.5,d=1)],(-60,13),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); k=konst(r); P_=telentang(r,34*d,k.kep*(1-d)+14*d); P_['kaki']=lutut_tekuk(r); Th=posisi_kepala(r,P_['pel'],P_['Rp'],P_['Rd'],P_['Rk'])
    for c in 'LR': P_['lengan'][c]=tangan_kepala(r,P_['Rk'],Th,c,maju=5.5,siku=(.35,1,.05),naik=3)
    return P_
@gerak('plank',[K(1.6,0,n=0),K(1.6,0,n=1)],(-60,12),matras=True,alas=.8)
def _(r,P):
    n=float(P['n']); phi,psi,pel,R,S=lurus(r,_siku(r)); P_=dict(pel=pel+V(0,0,.5*n),Rp=R,Rd=R@Ry(-1.2*n),Rk=R@Ry(-9+n),kaki=kaki_jinjit(r,psi),lengan={})
    for c,t in SISI.items():
        lo=V(S[0]+r.L[c].l2*.995-1,(r.bahu[1]-3)*t,5.0); P_['lengan'][c]=dict(ik=lo,kutub=V(-1,.30*t,-.9),tangan=r.R_tangan(c,V(1,-.12*t,-.02),V(0,-.35*t,-1)),jari=KEPAL)
    return P_
@gerak('mountain_climber',[K(.30,0,q=1),K(.30,0,q=-1)],(-60,12),matras=True,alas=.8,fps=30)
def _(r,P):
    q=float(P['q']); a=plank_tinggi(r); phi,psi,pel,R,S=lurus(r,a); x0=S[0]; ayun=np.cos(np.pi*q/2); Rd=Ry(phi+5+12*ayun); Rp=Ry(phi+9+14*ayun)
    pel=S+(V(0,0,0)-(posisi_bahu(r,V(0,0,0),Rp,Rd)))   # bahu tetap di atas tangan, panggul naik saat kaki bertukar
    P_=dict(pel=pel,Rp=Rp,Rd=Rd,Rk=Rd@Ry(-13),kaki={},lengan={c:telapak_tangan(r,c,x0-1,r.bahu[1]+4,yaw=-4,kutub=V(-1,.5*t,.3)) for c,t in SISI.items()})
    y=r.k('L Toe0')[1]
    for c,t,s in (('R',-1,(q+1)/2),('L',1,(1-q)/2)):
        A=jinjit(r,c,(0,y*.75*t),psi); H=pel+Rp@r.k(f'{c} Thigh'); W1=V(H[0]+13*r.S,(y*.6)*t,19.5*r.S); g=halus((s-.04)/.92)
        W=A['ik']+(W1-A['ik'])*g+V(0,0,5.5*np.sin(np.pi*g)); ps=psi+(40-psi)*g
        P_['kaki'][c]=A if g<=0 else dict(ik=W,kutub=V(1,.05*t,-.15+.5*g),telapak=Ry(ps),jari=Ry(8+(ps-8)*min(1,g*1.6)))
    return P_
@gerak('leg_raise',[K(1.3,.1,a=0),K(1.0,.2,a=1)],(-62,12),matras=True,alas=.8)
def _(r,P):
    a=float(P['a']); P_=telentang(r); 
    for c in 'LR': P_['kaki'][c]=kaki_arah(dir2(5+80*a,c,1),dir2(3+82*a,c,1),telapak=('p',28)); P_['lengan'][c]=tangan_lantai(r,P_,c)
    return P_
@gerak('bicycle_crunch',[K(.65,.05,q=1),K(.65,.05,q=-1)],(-56,16),matras=True,alas=.8,fps=20)
def _(r,P):
    q=float(P['q']); k=konst(r); P_=telentang(r,30,8); P_['Rd']=Ry(-90+31)@Rz(-34*q); P_['Rk']=Ry(-90+44)@Rz(-26*q)
    for c,s in (('R',(1+q)/2),('L',(1-q)/2)): P_['kaki'][c]=kaki_arah(dir2(20+66*s,c,3),dir2(15-19*s,c,1),telapak=('p',24-12*s))
    Th=posisi_kepala(r,P_['pel'],P_['Rp'],P_['Rd'],P_['Rk'])
    for c in 'LR': P_['lengan'][c]=tangan_kepala(r,P_['Rk'],Th,c,maju=3,siku=(.45,1,.0),naik=2)
    return P_
@gerak('dead_bug',[K(.8,0,q=0),K(1.0,.4,q=1),K(.8,0,q=0),K(1.0,.4,q=-1)],(-60,14),matras=True,alas=.8)
def _(r,P):
    q=float(P['q']); P_=telentang(r)
    for c,s in (('R',max(q,0)),('L',max(-q,0))): U=dir2(90+76*s,c,4+6*s); P_['lengan'][c]=lengan_arah(U,dir2(88+80*s,c,2+4*s),c,eng=V(0,-1,0),jari=RILEKS)
    for c,s in (('L',max(q,0)),('R',max(-q,0))): P_['kaki'][c]=kaki_arah(dir2(90-78*s,c,1),dir2(0+11*s,c,1),telapak=('p',4+14*s))
    return P_
@gerak('plank_samping',[K(1.2,.6,d=0),K(1.0,.2,d=1)],(14,11),matras='y',alas=.8)
def _(r,P):
    d=float(P['d']); y0=0; F=r.k('L Foot'); Lk=(r.L['L'].l3+r.L['L'].l4)*.998; zs=_siku(r)+.5; b=r.bahu; zk={'f':6.9,'m':8.4,'n':6.6}[r.nama]
    # kerangka: miring, sisi kanan di bawah. sudut = kemiringan badan terhadap lantai (kepala ke -Y)
    hz0=None
    def hip(al): return zk+Lk*np.sin(rad(al))+r.k('L Thigh')[1]
    def bahu_z(al,be): R=Rx(90-be); return hip(al)+(R@V(0,-b[1],b[2]))[2]
    al0=cari(lambda a:bahu_z(a,a)-zs,0,40); al=al0-6.2*d; be=cari(lambda q:bahu_z(al,q)-zs,-40,60)
    Rp=Rx(90-(al+be)/2); Rd=Rx(90-be); Rk=Rx(90-be*.6); hy=-Lk*np.cos(rad(al)); pel=V(0,hy,hip(al)); kaki={}
    for c,t in SISI.items():
        ank=V(2.5*t-2,0,zk+ (9.5 if c=='L' else 0)); tr=-nrm(pel+Rp@r.k(f'{c} Thigh')-ank); kaki[c]=dict(ik=ank,kutub=V(1,0,0),telapak=Rx(90-al)@Rz(-10*t))
    P_=dict(pel=pel,Rp=Rp,Rd=Rd,Rk=Rk,kaki=kaki,lengan={}); S=pel+Rd@V(b[0],-b[1],b[2]); S0=simpan(r,'ps',lambda:S.copy())
    E=V(S[0]+1,S[1]+0,konst(r).siku); P_['lengan']['R']=dict(ik=V(E[0]+r.L['R'].l2*.99,E[1]-2,4.9),kutub=V(-.6,0,-1),tangan=r.R_tangan('R',V(1,-.05,0),V(0,.35,-1)),jari=KEPAL)
    P_['lengan']['L']=lengan_arah(V(-.02,-.22,1),V(.04,-.12,1),'L',eng=V(0,1,.1),jari=DATAR,tangan=r.R_tangan('L',V(0,-.1,1),V(1,0,0)))
    return P_
@gerak('flutter_kick',[K(.35,0,q=1),K(.35,0,q=-1)],(-60,12),matras=True,alas=.8,fps=24)
def _(r,P):
    q=float(P['q']); P_=telentang(r,14,16)
    for c,t in SISI.items(): a=17+8*q*(-t); P_['kaki'][c]=kaki_arah(dir2(a,c,1),dir2(a-3,c,1),telapak=('p',34)); P_['lengan'][c]=tangan_lantai(r,P_,c)
    return P_
@gerak('side_crunch_berdiri',[K(.6,0,q=0),K(.6,.2,q=1),K(.6,0,q=0),K(.6,.2,q=-1)],(14,6))
def _(r,P):
    q=float(P['q']); s=abs(q); kn=q>0; sg=1 if kn else -1    # q=1: ke kanan (sisi -Y)
    Rp=Rx(5*s*sg); Rd=Rx(27*s*sg)@Ry(4*s); Rk=Rx(30*s*sg)@Ry(4*s); P_=berdiri(r,pel=V(0,2.5*s*sg,r.pinggul-.8*s),Rp=Rp,Rd=Rd,Rk=Rk,lebar=3); c='R' if kn else 'L'; t=SISI[c]
    if s>1e-3:
        T=belok(r.L[c].t,nrm(V(.50,.86*t,.10)),s); C=belok(r.L[c].c,nrm(V(-.10,.12*t,-1)),s); P_['kaki'][c]=kaki_arah(T,C,eng=nrm(V(0,1,0)*(1-s)+V(-.8*-t,.5,0)*s),telapak=('p',10+22*s))
    Th=posisi_kepala(r,P_['pel'],Rp,Rd,Rk)
    for c in 'LR': P_['lengan'][c]=tangan_kepala(r,Rk,Th,c,siku=(.22,1,.10))
    return P_
# ───────── KAKI & BOKONG ─────────
def dari_kaki(r,betis,paha,dx=0):
    """posisi panggul dari sudut betis & paha (derajat pada bidang samping), pergelangan tetap di posisi berdiri"""
    an=r.k('L Foot'); lt=V(an[0]+dx,0,r.tumit)+dir2(betis,'L')*r.L['L'].l4; return lt+dir2(paha,'L')*r.L['L'].l3
def lengan_depan(r,P,s,c,Rd):
    """dari menggantung ke lurus ke depan"""
    U=belok(Rd@dir2(-93,c,9),dir2(-1,c,2),s); F=belok(Rd@dir2(-81,c,4),dir2(2,c,-3),s); return lengan_arah(U,F,c,eng=V(0,-1,0),jari=[('rileks',1),('datar',s)],tangan=('p',SISI[c]*55*s))
@gerak('squat',[K(1.0,.1,d=0),K(1.1,.2,d=1)],(-54,8))
def _(r,P):
    d=float(P['d']); pg=dari_kaki(r,90-26*d-.5,90+88*d+.5); P_=berdiri(r,pel=V(pg[0],0,pg[2]),Rp=Ry(40*d),Rd=Ry(36*d),Rk=Ry(10*d),lebar=7,putar=16)
    for c,t in SISI.items(): P_['kaki'][c]['kutub']=V(1,.42*t,0); P_['lengan'][c]=lengan_depan(r,P_,d,c,I)
    return P_
def tangan_pinggang(r,P,c):
    t=SISI[c]; W=P['pel']+P['Rp']@V(-1.5,18.2*t*r.S,13.5*r.S); return dict(ik=W,kutub=P['Rd']@V(-.55,1*t,-.1),tangan=r.R_tangan(c,P['Rp']@nrm(V(.80,-.25*t,-.55)),P['Rp']@nrm(V(-.15,-1*t,-.15))),jari=[('datar',1),('rileks',.7)])
@gerak('lunge',[K(1.0,.1,d=0),K(1.1,.2,d=1)],(-58,8))
def _(r,P):
    d=float(P['d']); L=r.L['L']; dep=36*r.S; blk=-42*r.S; z0=r.tumit+np.sqrt((L.l3+L.l4)**2*.985-(dep-2)**2); z1=r.tumit+L.l4+3.5; P_=berdiri(r,pel=V(1.5*d,0,z0+(z1-z0)*d),Rp=Ry(3+3*d),Rd=Ry(2+4*d),Rk=Ry(2))
    y=r.k('L Foot')[1]; F=r.k('L Foot')[0]; P_['kaki']['R']=dict(telapak_datar(r,'R',dep-F,0,2),kutub=V(1,-.04,0)); P_['kaki']['L']=dict(jinjit(r,'L',(blk+6,y+2),44+12*d,3),kutub=V(1,.10,-.35))
    for c in 'LR': P_['lengan'][c]=tangan_pinggang(r,P_,c)
    return P_
@gerak('glute_bridge',[K(1.0,.1,d=0),K(.9,.8,d=1)],(-60,12),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); k=konst(r); sd=26*d; Rp=Ry(-90-sd-3*d); Rd=Ry(-90-sd+3*d); tmp=V(-konst(r).punggung+2,0,r.bahu[2]-3); C0=V(0,0,k.telentang)+Ry(-90)@tmp
    # panggul supaya titik punggung atas tetap
    T=V(0,0,0); K_=r.k; T=T+Rp@(K_('Spine'))+slerp(Rp,Rd,.30)@(K_('Spine1')-K_('Spine'))+slerp(Rp,Rd,.68)@(K_('Spine2')-K_('Spine1'))+Rd@(tmp-K_('Spine2')); pel=C0-T
    P_=dict(pel=pel,Rp=Rp,Rd=Rd,Rk=I,kaki=lutut_tekuk(r),lengan={}); P_['Rk']=kepala_lantai(r,P_); P0=telentang(r)
    for c in 'LR': P_['lengan'][c]=dict(tangan_lantai(r,P0,c,luar=10)); P_['lengan'][c]['ik']=P_['lengan'][c]['ik']-V(2,0,0)
    return P_
@gerak('wall_sit',[K(1.6,0,n=0),K(1.6,0,n=1)],(-40,8),benda=lambda r:[dict(mesh=2,R=Rz(180),t=(-konst(r).punggung-.6,0,0))])
def _(r,P):
    n=float(P['n']); L=r.L['L']; pz=r.tumit+L.l4+1.0+.3*n; P_=berdiri(r,pel=V(0,0,pz),Rp=Ry(-2),Rd=Ry(-1.5+n),Rk=Ry(2+n))
    for c,t in SISI.items():
        P_['kaki'][c]=dict(telapak_datar(r,c,0,0,5),kutub=V(1,.06*t,.6)); P_['kaki'][c]['ik']=V(L.l3*1.01,(r.k('L Foot')[1]+1)*t,r.tumit)
        P_['lengan'][c]=dict(ik=V(27*r.S,13.5*t,pz+9.8),kutub=V(-1,.5*t,-.4),tangan=r.R_tangan(c,V(1,-.05*t,-.10),V(0,0,-1)),jari=[('datar',1),('rileks',.6)])
    return P_
@gerak('jinjit',[K(.8,.1,d=0),K(.7,.5,d=1)],(-54,7))
def _(r,P):
    d=float(P['d']); psi=36*d; P_=berdiri(r); F=r.k('L Foot'); 
    for c,t in SISI.items(): B=r.k(f'{c} Toe0'); q=jinjit(r,c,(B[0],B[1]),psi,0); P_['kaki'][c]=q
    q=P_['kaki']['L']['ik']; P_['pel']=V(q[0]-F[0]-1.0*d,0,q[2]+r.pinggul-r.tumit-.35)
    for c in 'LR': P_['lengan'][c]=tangan_pinggang(r,P_,c)
    return P_
@gerak('side_lunge',[K(.9,.1,q=0),K(1.0,.2,q=1),K(.9,.1,q=0),K(1.0,.2,q=-1)],(16,8))
def _(r,P):
    q=float(P['q']); s=abs(q); sg=1 if q>0 else -1; L=r.L['L']; Lk=L.l3+L.l4; W=42*r.S; hy=r.k('L Thigh')[1]; z0=r.tumit+np.sqrt((Lk*.992)**2-(W-hy)**2)
    dy=-25*r.S*s*sg   # ke kanan = -Y
    zl=r.tumit+np.sqrt(max((Lk*.996)**2-(W-hy+abs(dy))**2-(7*s)**2,1)); bx=-15*s; P_=berdiri(r,pel=V(bx,dy,min(z0,zl)),Rp=Ry(26*s)@Rx(-3*s*sg),Rd=Ry(30*s),Rk=Ry(8*s))
    for c,t in SISI.items(): P_['kaki'][c]=dict(telapak_datar(r,c,0,0,10),kutub=V(1,.35*t,0)); P_['kaki'][c]['ik']=V(r.k('L Foot')[0],W*t,r.tumit)
    pus=P_['pel']+P_['Rd']@V(21,0,r.bahu[2]-7)
    for c,t in SISI.items(): P_['lengan'][c]=dict(ik=pus+P_['Rd']@V(0,5.2*t,-3),kutub=V(-.2,1*t,-.9),tangan=r.R_tangan(c,P_['Rd']@nrm(V(.45,-.30*t,.85)),P_['Rd']@V(-.3,-1*t,0)),jari=[('datar',1),('rileks',.4)])
    return P_
@gerak('donkey_kick',[K(.8,0,s=0),K(.8,.4,s=1)],(-62,12),matras=True,alas=.8)
def _(r,P):
    s=float(P['s']); P_=merangkak(r); T=belok(V(-.02,0,-1),dir2(171,'R',2),s); C=belok(dir2(181.5,'R',-1),dir2(92,'R',0),s); C=nrm(dir2(181.5-89.5*s,'R',-1)); P_['kaki']['R']=kaki_arah(T,C,telapak=('p',66*(1-s)+2*s)); P_['Rp']=P_['Rp']@Ry(3*s); return P_
def lompat_kaki(r,P,psi,putar=8):
    """kaki menggantung saat melompat"""
    for c,t in SISI.items(): P['kaki'][c]=kaki_arah(dir2(-86,c,3),dir2(-97,c,2),telapak=('p',psi))
@gerak('squat_jump',[K(.45,.12,d=1,z=0,a=0),K(.22,0,d=.05,z=0,a=.75),K(.18,.04,d=.02,z=1,a=1),K(.18,0,d=.12,z=0,a=.6)],(-54,8),fps=30)
def _(r,P):
    d,z,a=float(P['d']),float(P['z']),float(P['a']); pg=dari_kaki(r,90-26*d-.5,90+86*d+.5); nk=np.clip((.35-d)/.35,0,1); h=16*z; psi=30*nk; F=r.k('L Foot'); P_=berdiri(r,pel=V(pg[0],0,pg[2]),Rp=Ry(42*d),Rd=Ry(38*d),Rk=Ry(12*d-4*a),lebar=5,putar=12)
    for c,t in SISI.items():
        q=telapak_datar(r,c,0,5,12); yaw=12*t; B=Rz(yaw)@(r.k(f'{c} Toe0')-F*V(1,t,1)); j=jinjit(r,c,(q['ik'][0]+B[0],q['ik'][1]+B[1]),psi,yaw,V(1,.35*t,0)); P_['kaki'][c]=j
    ang=P_['kaki']['L']['ik'][2]-r.tumit; maju=P_['kaki']['L']['ik'][0]-F[0]; P_['pel']=P_['pel']+V(maju*.9,0,ang-.4+h)
    if z>0:
        for c,t in SISI.items(): b=P_['kaki'][c]; b['ik']=b['ik']+V(-2*z,0,h-0.5*z); b['telapak']=b['telapak']@Ry(18*z); b['jari']=b['telapak']
    for c,t in SISI.items(): an=-140+215*a; P_['lengan'][c]=lengan_arah(dir2(an,c,10),dir2(an+12+10*np.sin(np.pi*a),c,6),c,eng=V(0,-1,0),jari=RILEKS)
    return P_
# ───────── KARDIO ─────────
def lengan_buka(r,c,o,Rd=I,atas=80):
    """lengan dari samping badan ke atas lewat samping (0..1)"""
    t=SISI[c]; a=-82+(82+atas)*o; U=Rd@dirf(a,c,6); F=Rd@dirf(a+10*o+4,c,10-4*o); e=Rx(t*(a+90))@V(0,-1,0); return lengan_arah(U,F,c,eng=Rd@e,jari=[('rileks',1),('datar',o)],tangan=('p',-t*(20+60*o)))
@gerak('jumping_jack',[K(.30,.04,o=0),K(.30,.04,o=1)],(16,6),fps=30)
def _(r,P):
    o=float(P['o']); u=np.sin(np.pi*o); L=r.L['L']; Lk=(L.l3+L.l4)*.985; W=9+27*r.S*o; h=5*u; psi=14+10*u; hy=r.k('L Thigh')[1]; P_=berdiri(r); F=r.k('L Foot')
    for c,t in SISI.items():
        yaw=(5+10*o)*t; B=Rz(yaw)@V(r.k('L Toe0')[0]-F[0],0,0); j=jinjit(r,c,(F[0]+B[0],W*t+B[1]),psi,yaw,V(1,.25*t,0)); j['ik']=j['ik']+V(0,0,h); 
        if h>0.3: j['jari']=None
        P_['kaki'][c]=j; P_['lengan'][c]=lengan_buka(r,c,o)
    q=P_['kaki']['L']['ik']; P_['pel']=V(0,0,q[2]+np.sqrt(Lk**2-(W-hy)**2-(q[0]-0)**2)); return P_
@gerak('step_jack',[K(.4,0,q=0),K(.45,.1,q=1),K(.4,0,q=0),K(.45,.1,q=-1)],(16,6),fps=20)
def _(r,P):
    q=float(P['q']); s=abs(q); sg=1 if q>0 else -1; c1='R' if q>0 else 'L'; L=r.L['L']; Lk=(L.l3+L.l4)*.99; W=40*r.S; hy=r.k('L Thigh')[1]; F=r.k('L Foot'); t1=SISI[c1]; dy=t1*13*s*r.S
    P_=berdiri(r); P_['kaki'][c1]=telapak_datar(r,c1,0,W*s*.95,8,naik=3.5*np.sin(np.pi*s)); P_['Rp']=Rx(0)
    dd=max(abs(F[1]+W*s*.95-abs(dy)-hy),abs(F[1]+abs(dy)-hy)); P_['pel']=V(0,dy,r.tumit+np.sqrt(Lk**2-dd**2-F[0]**2))
    for c in 'LR': P_['lengan'][c]=lengan_buka(r,c,s)
    return P_
def ayun_lengan(r,c,a,Rd=I,tekuk=85,amp=1.0):
    """a: -1 belakang .. +1 depan (lengan lari)"""
    U=Rd@dir2(-93+38*a*amp+(-6 if a<0 else 0),c,9); F=Rd@dir2(-93+38*a*amp+tekuk+12*a,c,-6); return lengan_arah(U,F,c,eng=Rd@V(0,-1,.05*SISI[c]),jari=[('rileks',1),('kepal',.7)])
def angkat_kaki(r,P,c,s,T1,C1,p1,psi0=26):
    """kaki dari menapak (s=0): tumit dulu, lalu melangkah naik ke arah paha T1 / betis C1 (s=1)"""
    t=SISI[c]; F,B=r.k(f'{c} Foot'),r.k(f'{c} Toe0'); s0=.22; A=jinjit(r,c,(B[0],B[1]),psi0*min(1,s/s0),4*t)
    if s<=s0: return A
    g=(s-s0)/(1-s0); H=P['pel']+P['Rp']@r.k(f'{c} Thigh'); W1=H+nrm(T1)*r.L[c].l3+nrm(C1)*r.L[c].l4; W=A['ik']+(W1-A['ik'])*np.array([g**1.35,g,g**.85]); return dict(ik=W,kutub=V(1,.05*t,.25),telapak=Rz(4*t*(1-g))@Ry(psi0+(p1-psi0)*g),jari=Rz(4*t*(1-g))@Ry(3+(psi0+(p1-psi0)*g-3)*min(1,2*g)))
@gerak('jalan_di_tempat',[K(.42,.04,q=1),K(.42,.04,q=-1)],(-52,7),fps=20)
def _(r,P):
    q=float(P['q']); P_=berdiri(r,pel=V(0,1.6*q,r.pinggul-.5),Rp=Rx(1.5*q),Rd=Rz(-4*q),Rk=I)
    for c,t,s in (('R',-1,max(q,0)),('L',1,max(-q,0))):
        if s>.01: P_['kaki'][c]=angkat_kaki(r,P_,c,s,dir2(-20,c,3),dir2(-98,c,0),10)
    P_['lengan']['R']=ayun_lengan(r,'R',-q,P_['Rd'],tekuk=62); P_['lengan']['L']=ayun_lengan(r,'L',q,P_['Rd'],tekuk=62); return P_
def lari(r,q,paha,betis,badan=4,lutut_c=None):
    """lari di tempat. q=+1 kaki kanan terangkat"""
    s=(1+q)/2; mel=np.sin(np.pi*np.clip(s,0,1)); h=4.5*mel; F=r.k('L Foot'); P_=berdiri(r,pel=V(0,1.0*q,r.pinggul+2.0+h),Rp=Ry(badan*.6),Rd=Rz(-7*q)@Ry(badan),Rk=Ry(badan*.4))
    for c,t,u in (('R',-1,s),('L',1,1-s)):
        if u<.5:
            g=u*2; j=jinjit(r,c,(r.k('L Toe0')[0]-2,F[1]*.8*t),16+14*g,3*t,V(1,.1*t,0)); 
            T0=(P_['pel']+P_['Rp']@r.k(f'{c} Thigh')); j['ik']=j['ik']+V(0,0,h*(1 if u>0 else 0)); P_['kaki'][c]=j
        else:
            g=(u-.5)*2; g=g*g*(3-2*g) if False else g; T=belok(dir2(-87,c,2),paha(c),g); C=belok(dir2(-108,c,1),betis(c),g); P_['kaki'][c]=kaki_arah(T,C,telapak=('p',26-14*g))
    P_['lengan']['R']=ayun_lengan(r,'R',-q,P_['Rd'],tekuk=95); P_['lengan']['L']=ayun_lengan(r,'L',q,P_['Rd'],tekuk=95); return P_
@gerak('high_knees',[K(.26,0,q=1),K(.26,0,q=-1)],(-54,7),fps=30)
def _(r,P): return lari(r,float(P['q']),lambda c:dir2(2,c,3),lambda c:dir2(-98,c,0),0)
@gerak('butt_kicks',[K(.26,0,q=1),K(.26,0,q=-1)],(-70,7),fps=30)
def _(r,P): return lari(r,float(P['q']),lambda c:dir2(-94,c,2),lambda c:dir2(140,c,1),6)
def _burpee_kunci(r):
    def h():
        L=r.L['L']; o={}
        o['berdiri']=dict(j=0)
        return o
    return simpan(r,'bp',h)
@gerak('burpee',[K(.40,.05,f=0),K(.50,.05,f=1),K(.35,.12,f=2),K(.35,.05,f=3),K(.42,0,f=4),K(.20,.03,f=5),K(.20,0,f=6)],(-60,9),fps=24,matras=True,alas=.8)
def _(r,P):
    # f: 0 berdiri, 1 jongkok tangan di lantai, 2 plank, 3 jongkok, 4 berdiri jinjit, 5 lompat, 6 mendarat (=0)
    f=float(P['f']); ia,ib=P['_i']; u=P['_u']; A=_bp(r,ia); B=_bp(r,ib)
    if ia==ib: return _bp_pose(r,A)
    def ca(x,y): return x+(y-x)*u
    C={k:(slerp(A[k],B[k],u) if A[k].shape==(3,3) else ca(A[k],B[k])) if isinstance(A[k],np.ndarray) else ca(A[k],B[k]) for k in A}
    lon=np.sin(np.pi*u) if (ia,ib) in((1,2),(2,3)) else 0; C['fz']=C['fz']+9.0*lon; C['px']=C['px']+V(0,0,15.0*lon); return _bp_pose(r,C)
def _bp(r,i):
    def h(i=i):
        a=plank_tinggi(r); F=r.k('L Foot'); L=r.L['L']; xh=27*r.S; phi,psi,pel,R,S=lurus(r,a); geser=xh-S[0]
        bd=dict(px=V(0,0,r.pinggul-.4),Rp=I.copy(),Rd=I.copy(),Rk=I.copy(),fx=0.0,fz=0.0,psi=0.0,g=0.0,la=-90.0,lb=12.0,lw=4.0)
        if i in(0,): return bd
        if i in(1,3):
            Rp=Ry(74); Rd=Ry(86); Sx=xh-1; 
            # cari panggul supaya bahu di atas tangan
            S0=Rp@V(0,0,0)+posisi_bahu(r,V(0,0,0),Rp,Rd); px=V(Sx-S0[0]-4,0,0); zS=a*.93; pz=max(24*r.S,min(zS-S0[2],42*r.S)); return dict(px=V(px[0],0,pz),Rp=Rp,Rd=Rd,Rk=Ry(46),fx=0.0,fz=0.0,psi=24.0,g=1.0,la=-90.0,lb=0.0,lw=6.0)
        if i==2: B=r.k('L Toe0'); return dict(px=pel+V(geser,0,0),Rp=R,Rd=R,Rk=R@Ry(-10),fx=float(geser-B[0]),fz=0.0,psi=float(psi),g=1.0,la=-90.0,lb=0.0,lw=0.0)
        if i==4: return dict(bd,px=V(3,0,r.pinggul+6.0),psi=26.0,la=70.0,lb=12.0,Rk=Ry(-6))
        if i==5: return dict(bd,px=V(3,0,r.pinggul+22),fz=16.0,psi=40.0,la=84.0,lb=6.0,Rk=Ry(-8))
        if i==6: return dict(bd,px=V(1,0,r.pinggul-3.0),psi=6.0,la=20.0,lb=25.0)
    return simpan(r,f'bp{i}',h)
def posisi_bahu(r,pel,Rp,Rd):
    k=r.k; T=np.array(pel,float); T=T+Rp@k('Spine')+slerp(Rp,Rd,.30)@(k('Spine1')-k('Spine'))+slerp(Rp,Rd,.68)@(k('Spine2')-k('Spine1'))+Rd@(V(r.bahu[0],0,r.bahu[2])-k('Spine2')); return T
def _bp_pose(r,C):
    P_=dict(pel=C['px'],Rp=C['Rp'],Rd=C['Rd'],Rk=C['Rk'],kaki={},lengan={}); B=r.k('L Toe0'); xh=27*r.S; S=posisi_bahu(r,C['px'],C['Rp'],C['Rd'])
    for c,t in SISI.items():
        j=jinjit(r,c,(B[0]+C['fx'],(B[1]*.8+C['lw'])*t),C['psi'],5*t); j['ik']=j['ik']+V(0,0,C['fz']); dh=nrm(j['ik']-(C['px']+C['Rp']@r.k(f'{c} Thigh'))); j['kutub']=V(-dh[2],(.04+.05*C['lw']*C['g']+.08*(1-C['g']))*t,dh[0]); P_['kaki'][c]=j
        U=C['Rd']@dir2(C['la'],c,9) if C['g']<1 else None
        g=C['g']; q=telapak_tangan(r,c,xh,r.bahu[1]+3,yaw=-4,kutub=V(-1,.6*t,.3))
        if g>=.999: P_['lengan'][c]=q
        else:
            U=dir2(C['la'],c,9); F=dir2(C['la']+C['lb'],c,4); SS=S+C['Rd']@V(0,r.bahu[1]*t,0); W=SS+U*r.L[c].l1+F*r.L[c].l2; W=W+(q['ik']-W)*halus(g); Rf=lengan_arah(U,F,c,eng=V(0,-1,0)); Rh=peta(r.L[c].f,r.L[c].engf,F,nrm(Rf['eng']-F*(Rf['eng']@F)))
            P_['lengan'][c]=dict(ik=W,kutub=nrm(V(-1,.35*t,-.3)),tangan=slerp(Rh,q['tangan'],halus(g)),jari=[('rileks',1),('datar',g)])
    return P_
# ───────── PEREGANGAN ─────────
@gerak('regang_leher',[K(1.2,.3,q=0),K(1.4,1.6,q=1),K(1.2,.3,q=0),K(1.4,1.6,q=-1)],(12,5),pusat=lambda k:[12,5,k[2],0,k[4]*1.52,24,30,k[7]*.50])
def _(r,P):
    q=float(P['q']); s=abs(q); sg=1 if q>0 else -1; Rd=Rx(1.5*s*sg); Rk=Rx(32*s*sg)@Ry(3); P_=berdiri(r,Rd=Rd,Rk=Rk,lebar=2); c='R' if q>0 else 'L'; t=SISI[c]
    if s>1e-3:
        Th=posisi_kepala(r,P_['pel'],I,Rd,Rk); a=P_['lengan'][c]; S=posisi_bahu(r,P_['pel'],I,Rd)+Rd@V(0,r.bahu[1]*t,0); W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W1=Th+Rk@V(0.5,3.0*t,21.5); m=halus(s); W=W0+(W1-W0)*m+V(6,16*t,0)*np.sin(np.pi*m)
        Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng']); P_['lengan'][c]=dict(ik=W,kutub=V(.05,1*t,-.15+.4*m),tangan=slerp(Rf,r.R_tangan(c,Rk@nrm(V(.05,-.86*t,-.52)),Rk@nrm(V(0,.30*t,-1))),m),jari=[('rileks',1),('datar',.55*m)])
    return P_
@gerak('regang_bahu',[K(1.0,.2,q=0),K(1.2,2.0,q=1),K(1.0,.2,q=0),K(1.2,2.0,q=-1)],(18,6),pusat=lambda k:[18,6,k[2],0,k[4]*1.40,30,36,k[7]*.60])
def _(r,P):
    q=float(P['q']); s=halus(abs(q)); P_=berdiri(r,lebar=2)
    # susun untuk lengan kanan menyilang, cermin bila q<0
    if s>1e-3:
        c='R'; a=P_['lengan'][c]; U=belok(a['u'],nrm(V(.62,.78,-.04)),s); F=belok(a['f'],nrm(V(.10,1.0,.02)),s); P_['lengan'][c]=lengan_arah(U,F,c,eng=nrm(V(0,-1,0)*(1-s)+V(0,.1,-1)*-s),jari=RILEKS,tangan=('p',0)); S=posisi_bahu(r,P_['pel'],I,I)+V(0,-r.bahu[1],0); siku=S+nrm(V(.62,.78,-.04))*r.L[c].l1
        c='L'; a=P_['lengan'][c]; S=posisi_bahu(r,P_['pel'],I,I)+V(0,r.bahu[1],0); W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W1=siku+V(9.6,2.2,-3.6); W=W0+(W1-W0)*s+V(14,5,0)*np.sin(np.pi*s); Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng'])
        P_['lengan'][c]=dict(ik=W,kutub=V(.25,.75,-1),tangan=slerp(Rf,r.R_tangan(c,nrm(V(-.55,-.74,.42)),nrm(V(-.80,.60,-.05))),s),jari=[('rileks',1),('genggam',.45*s)])
        P_['Rd']=Rz(6*s); P_['Rk']=Rz(2*s)
    return P_ if q>=0 else cermin(P_)
@gerak('regang_trisep',[K(1.0,.2,q=0),K(1.4,2.0,q=1),K(1.0,.2,q=0),K(1.4,2.0,q=-1)],(18,6),pusat=lambda k:[18,6,k[2],0,k[4]*1.30,30,40,k[7]*.70])
def _(r,P):
    q=float(P['q']); s=halus(abs(q)); P_=berdiri(r,lebar=2)
    if s>1e-3:
        c='R'; a=P_['lengan'][c]; Ut=nrm(V(.10,.02,1)); 
        tengah=nrm(V(.55,-.75,-.1)); U=belok(a['u'],tengah,s*2) if s<.5 else belok(tengah,Ut,s*2-1); Ft=nrm(V(-.42,.30,-.90)); Fm=nrm(V(.55,-.45,.6)); F=belok(a['f'],Fm,s*2) if s<.5 else belok(Fm,Ft,s*2-1)
        P_['lengan'][c]=lengan_arah(U,F,c,eng=V(0,-1,0) if s<.5 else V(.0,-1,.1),jari=RILEKS,tangan=('p',0),bahu=.26); S=posisi_bahu(r,P_['pel'],I,I)+V(0,-r.bahu[1],0); siku=S+V(0,1,3)+Ut*r.L[c].l1
        c='L'; a=P_['lengan'][c]; S=posisi_bahu(r,P_['pel'],I,I)+V(0,r.bahu[1],0); W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W1=siku+V(-2.5,9.5,4.0); W=W0+(W1-W0)*s+V(14,16,0)*np.sin(np.pi*s); Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng'])
        P_['lengan'][c]=dict(ik=W,kutub=V(.15,1,.05),tangan=slerp(Rf,r.R_tangan(c,nrm(V(.10,-1,-.05)),nrm(V(.1,-.15,-1))),s),jari=[('rileks',1),('genggam',.5*s)],bahu=.26)
        P_['Rk']=Ry(6*s)@Rx(-3*s); P_['Rd']=Rx(-2*s)
    return P_ if q>=0 else cermin(P_)
@gerak('cobra',[K(1.2,.3,d=0),K(1.4,1.8,d=1)],(-58,10),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); k=konst(r); Rp=Ry(90-13*d); Rd=Ry(90-50*d); Rk=Rd@Ry(-10-4*d); z=k.tengkurap+1.6*d; P_=tengkurap(r,Rd,Rp,(1-2*d,1),70,3); P_['pel']=V(0,0,z); P_['Rk']=Rk; xh=simpan(r,'cb',lambda:(V(0,0,0)+Ry(90)@shoulder(r))[0]-14)
    for c,t in SISI.items(): P_['lengan'][c]=telapak_tangan(r,c,xh,r.bahu[1]+4,yaw=0,kutub=V(-1,.42*t,.35))
    return P_
def berlutut(r):
    k=konst(r); P=dict(Rp=I,Rd=I,Rk=I,pel=V(0,0,k.lutut+r.L['L'].l3*.998),lengan={},kaki={c:kaki_arah(V(-.01,0,-1),dir2(181,c,-1),telapak=('p',68)) for c in 'LR'})
    for c in 'LR': P['lengan'][c]=lengan_samping(r,c)
    return P
@gerak('child_pose',[K(1.6,.3,d=0),K(1.9,2.0,d=1)],(-60,12),matras=True,alas=.8)
def _(r,P):
    d=float(P['d']); k=konst(r); L=r.L['L']; lt=V(0,0,k.lutut); tp=90+66*d; T=-dir2(tp,'L'); pel=lt-T*L.l3; hd=halus(d*1.0); Rp=Ry(82*hd); Rd=Ry(108*hd); Rk=Ry({'f':112,'m':101,'n':108}[r.nama]*hd)
    P_=dict(pel=pel,Rp=Rp,Rd=Rd,Rk=Rk,lengan={},kaki={})
    for c,t in SISI.items():
        P_['kaki'][c]=kaki_arah(nrm(V(T[0],.10*t*d,T[2])),dir2(181,c,-2-3*d),telapak=('p',68)); a=lengan_samping(r,c); S=posisi_bahu(r,pel,Rp,Rd)+Rd@V(0,r.bahu[1]*t,0)
        xh=simpan(r,'cp',lambda:0) ; W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; S1=_cp_bahu(r)+V(0,r.bahu[1]*t,0); W1=V(S1[0]+r.lengan*.94,S1[1]+1*t,r.telapak[c]); m=halus(d); W=W0+(W1-W0)*m+V(10,0,14)*np.sin(np.pi*m); Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng'])
        P_['lengan'][c]=dict(ik=W,kutub=V(-.3,.7*t,.5-1.0*(1-m)),tangan=slerp(Rf,r.R_tangan(c,V(1,-.05*t,0),-Z),m),jari=[('rileks',1),('datar',m)])
    return P_
def _cp_bahu(r):
    def h():
        k=konst(r); L=r.L['L']; T=-dir2(156,'L'); return posisi_bahu(r,V(0,0,k.lutut)-T*L.l3,Ry(82),Ry(108))
    return simpan(r,'cpb',h)
@gerak('regang_bungkuk',[K(1.2,.3,d=0),K(1.6,2.0,d=1)],(-66,8))
def _(r,P):
    d=float(P['d']); pg=dari_kaki(r,90-1*d-.5,90+9*d+.5); Rp=Ry(88*d); Rd=Ry(138*d); Rk=Ry(158*d); P_=berdiri(r,pel=V(pg[0],0,pg[2]),Rp=Rp,Rd=Rd,Rk=Rk,lebar=1); m=halus(d); F=r.k('L Foot')
    for c,t in SISI.items():
        a=lengan_samping(r,c); S=posisi_bahu(r,P_['pel'],Rp,Rd)+Rd@V(0,r.bahu[1]*t,0); W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W1=V(F[0]+13,(F[1]+4.0)*t,r.tumit+13); W=W0+(W1-W0)*m; Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng'])
        P_['lengan'][c]=dict(ik=W,kutub=V(.2,1*t,.1),tangan=slerp(Rf,r.R_tangan(c,nrm(V(-.15,-.15*t,-1)),nrm(V(-1,-.1*t,.1))),m),jari=[('rileks',1),('datar',.5*m)])
    return P_
@gerak('regang_paha',[K(1.0,.2,s=0),K(1.4,2.0,s=1)],(-72,7),benda=lambda r:[dict(mesh=1,R=Rz(-90),t=(4,54*r.S,0))])
def _(r,P):
    s=halus(float(P['s'])); P_=berdiri(r,pel=V(0,1.8*s,r.pinggul-.4),Rp=Ry(-2*s),Rd=Ry(3*s)); c='R'; L=r.L[c]; T=belok(L.t,dir2(-97,c,1),s); C=belok(L.c,dir2(112,c,-1),min(1,s)) if s<=0 else nrm(dir2(-93+(-155)*s,c,-1)); C=nrm(dir2(-94-154*s,c,-1)); P_['kaki'][c]=kaki_arah(T,C,telapak=('p',3-40*np.sin(np.pi*min(1,s*1.25))*(s<.8)+41*s)) if s>1e-3 else P_['kaki'][c]
    H=P_['pel']+P_['Rp']@r.k('R Thigh'); an=H+T*L.l3+C*L.l4; a=P_['lengan'][c]; S=posisi_bahu(r,P_['pel'],P_['Rp'],P_['Rd'])+P_['Rd']@V(0,-r.bahu[1],0); W0=S+a['u']*L.l1+a['f']*L.l2; W1=an+V(-3.0,-6.5,5.5); W=W0+(W1-W0)*s+V(-6,-9,0)*np.sin(np.pi*s); Rf=peta(L.f,L.engf,a['f'],a['eng'])
    P_['lengan'][c]=dict(ik=W,kutub=V(-1,-.5,.1),tangan=slerp(Rf,r.R_tangan(c,nrm(V(.05,.35,-1)),nrm(V(.55,.85,.25))),s),jari=[('rileks',1),('genggam',.8*s)])
    t=1; W=V(4,54*r.S-21.5*1.0-2,86.5+r.hp); c='L'; P_['lengan'][c]=dict(ik=W,kutub=V(-1,.4,-.2),tangan=r.R_tangan(c,nrm(V(.25,1,-.12)),-Z),jari=[('datar',1),('genggam',.35)]); return P_
@gerak('regang_samping',[K(1.0,.2,q=0),K(1.4,2.0,q=1),K(1.0,.2,q=0),K(1.4,2.0,q=-1)],(14,6))
def _(r,P):
    q=float(P['q']); s=halus(abs(q)); Rd=Rx(-26*s); Rp=Rx(-4*s); P_=berdiri(r,pel=V(0,-3.5*s,r.pinggul-1.2-.6*s),Rp=Rp,Rd=Rd,Rk=Rx(-30*s),lebar=7,putar=8)   # tangan kanan naik, badan condong ke kiri (+Y)
    if s>1e-3:
        c='R'; t=-1; a0=-82; at=94; a=a0+(at-a0)*s; U=Rd@dirf(a,c,6); F=Rd@dirf(a+30*s+4,c,8); P_['lengan'][c]=lengan_arah(U,F,c,eng=Rd@Rx(t*(a+90))@V(0,-1,0),jari=[('rileks',1),('datar',s)],tangan=('p',55*s))
        P_['lengan']['L']=belok_ke(r,P_,'L',tangan_pinggang(r,P_,'L'),s)
    return P_ if q>=0 else cermin(P_)
def belok_ke(r,P,c,tuju,s):
    """dari lengan menggantung ke target IK"""
    t=SISI[c]; a=lengan_samping(r,c,Rd=P['Rd']); S=posisi_bahu(r,P['pel'],P['Rp'],P['Rd'])+P['Rd']@V(0,r.bahu[1]*t,0); W0=S+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W=W0+(tuju['ik']-W0)*s+V(0,5*t,0)*np.sin(np.pi*s); Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng']); return dict(ik=W,kutub=tuju['kutub'],tangan=slerp(Rf,tuju['tangan'],s),jari=tuju['jari'])
@gerak('peluk_lutut',[K(1.2,.2,q=0),K(1.4,2.0,q=1),K(1.2,.2,q=0),K(1.4,2.0,q=-1)],(-58,14),matras=True,alas=.8)
def _(r,P):
    q=float(P['q']); s=halus(abs(q)); P_=telentang(r,5*s); L=r.L['R']
    for c,t in SISI.items():
        if c=='R': T=dir2(4+116*s,c,4*(1-s)+2); C=dir2(3-28*s,c,1); P_['kaki'][c]=kaki_arah(T,C,telapak=('p',30-20*s)); lt=P_['pel']+P_['Rp']@r.k('R Thigh')+T*L.l3; tul=lt+C*L.l4*.20+V(0,0,1)*0
        else: P_['kaki'][c]=kaki_arah(dir2(3,c,2),dir2(2,c,1),telapak=('p',26))
    up=nrm(np.cross(Y,C)) if s>0 else Z; up=nrm(V(-C[2],0,C[0])) if V(-C[2],0,C[0])[2]>0 else nrm(V(C[2],0,-C[0]))
    for c,t in SISI.items():
        q0=tangan_lantai(r,P_,c); W1=lt+C*L.l4*.20+up*7.0+V(0,6.2*t,0); W=q0['ik']+(W1-q0['ik'])*s+V(0,7*t,10)*np.sin(np.pi*s); P_['lengan'][c]=dict(ik=W,kutub=V(.1,1*t,.35-.7*s),tangan=slerp(q0['tangan'],r.R_tangan(c,nrm(V(.10,-.92*t,.25)),-up),s),jari=[('datar',1),('genggam',.8*s)])
    return P_ if q>=0 else cermin(P_)
@gerak('regang_dada',[K(1.0,.2,s=0),K(1.4,2.0,s=1)],(-128,7),pusat=lambda k:[-128,7,k[2],0,k[4]*1.30,30,36,k[7]*.70])
def _(r,P):
    s=halus(float(P['s'])); Rd=Ry(-9*s); P_=berdiri(r,Rd=Rd,Rk=Ry(-12*s),lebar=2); S=posisi_bahu(r,P_['pel'],I,Rd)
    for c,t in SISI.items():
        a=lengan_samping(r,c,Rd=Rd); SS=S+Rd@V(-1.5*s,r.bahu[1]*t,0); W0=SS+a['u']*r.L[c].l1+a['f']*r.L[c].l2; W1=V(S[0]-31*r.S,4.2*t,S[2]-37*r.S); W=W0+(W1-W0)*s+V(-5,6*t,0)*np.sin(np.pi*s); Rf=peta(r.L[c].f,r.L[c].engf,a['f'],a['eng'])
        P_['lengan'][c]=dict(ik=W,kutub=V(-.3,1*t,.1),tangan=slerp(Rf,r.R_tangan(c,nrm(V(-.42,-.45*t,-.80)),nrm(V(.35,-1*t,.2))),s),jari=[('rileks',1),('genggam',.75*s)],bahu=.24)
    return P_
@gerak('diam',[K(1.7,0,n=0),K(1.7,0,n=1)],(-30,5),fps=10)
def _(r,P):
    n=float(P['n']); P_=berdiri(r,Rd=Ry(-1.5*n),Rk=Ry(1.0*n),lebar=2.5,putar=10); 
    for c in 'LR': P_['lengan'][c]=lengan_samping(r,c,luar=11+1.2*n,depan=-92,tekuk=14)
    return P_
# ── gaya penyemangat (bukan latihan): menyapa, menyemangati, minum saat istirahat, bersorak saat selesai ──
def santai(r,ayun=0.0,buka=0.0):
    """berdiri santai bertumpu di kaki kanan, pinggul miring"""
    S=r.S; P_=berdiri(r,pel=V(0,(-3.6+.5*ayun)*S,r.pinggul-1.5*S),Rp=Rx(-4.5)@Rz(4),Rd=Rx(3.0+.6*ayun)@Rz(-2),lebar=1.5+buka); P_['Rk']=Rx(5+1.2*ayun)@Rz(-5)
    P_['kaki']['R']=telapak_datar(r,'R',-1,0,8); P_['kaki']['L']=dict(telapak_datar(r,'L',5*S,4.5*S+buka,20),kutub=V(1,.35,0)); return P_
def lengan_sudut(r,c,Rd,ua,ud,fa,fd,**kw):
    """lengan di bidang depan: sudut atas/bawah (0 = samping, 90 = atas) dan ke depan"""
    U=Rd@dirf(ua,c,ud); F=Rd@dirf(fa,c,fd); return lengan_arah(U,F,c,eng=Rd@V(.35,-1*0-.6,.7*SISI[c]),**kw)
@gerak('sapa',[K(.45,.05,s=1,w=0),K(.24,0,s=1,w=1),K(.26,0,s=1,w=-1),K(.26,0,s=1,w=1),K(.26,0,s=1,w=-1),K(.26,0,s=1,w=1),K(.55,1.3,s=0,w=0)],(-14,4),fps=20,pusat=lambda k:[k[0],k[1],0,0,91,28,36,91])
def _(r,P):
    q=float(P['s']); w=float(P['w']); P_=santai(r,ayun=1-2*q); P_['Rk']=Rx(5+4*q)@Rz(-5+8*q)@Ry(-2*q); P_['lengan']['R']=tangan_pinggang(r,P_,'R')
    ua=-79+47*q; fa=-82+(172+15*w)*q; U=P_['Rd']@dirf(ua,'L',4+16*q*(1-q)*4+10*q); F=P_['Rd']@dirf(fa,'L',8+26*np.sin(np.pi*q)+8*q); a=lengan_arah(U,F,'L',eng=nrm(P_['Rd']@V(.15+.8*q,-1+.9*q,.1)),jari=[('rileks',1),('datar',q)])
    if q>.02: T0=peta(r.L['L'].f,r.L['L'].engf,F,nrm(a['eng']-F*(a['eng']@F))); a['tangan']=slerp(T0,r.R_tangan('L',nrm(F+P_['Rd']@V(0,.10*w,0)),nrm(V(1,.12,.05))),halus(q))
    P_['lengan']['L']=a; return P_
@gerak('semangat',[K(.26,.03,d=0),K(.20,.08,d=1)],(-22,5),fps=30,pusat=lambda k:[k[0],k[1],0,0,91,28,36,91])
def _(r,P):
    d=float(P['d']); S=r.S; P_=berdiri(r,pel=V(1.5,0,r.pinggul-(1.6+3.2*d)*S),Rp=Ry(4),Rd=Ry(4+5*d),lebar=5,putar=14); P_['Rk']=Ry(1+6*d)
    B=posisi_bahu(r,P_['pel'],P_['Rp'],P_['Rd'])
    for c,t in SISI.items(): W=B+P_['Rd']@V(20.5*S,9.5*t*S,(-7.5-7.5*d)*S); P_['lengan'][c]=dict(ik=W,kutub=V(-.25,.75*t,-1),tangan=r.R_tangan(c,P_['Rd']@nrm(V(.30,-.10*t,1)),P_['Rd']@nrm(V(-.55,-1*t,.1))),jari=KEPAL,bahu=.24)
    return P_
@gerak('minum',[K(.7,.9,m=0),K(.8,1.5,m=1)],(-20,4),fps=15,benda=lambda r:[_botol(r,'R')],pusat=lambda k:[k[0],k[1],0,0,91,28,36,91])
def _(r,P):
    m=halus(float(P['m'])); S=r.S; P_=santai(r,ayun=m); P_['Rk']=Rx(2)@Rz(-4)@Ry(-13*m); P_['lengan']['L']=tangan_pinggang(r,P_,'L'); B=posisi_bahu(r,P_['pel'],P_['Rp'],P_['Rd'])
    H=posisi_kepala(r,P_['pel'],P_['Rp'],P_['Rd'],P_['Rk']); mulut=H+P_['Rk']@V(MULUT[r.nama][0],0,MULUT[r.nama][1]); sb=nrm(V(-.20,.10,1)*(1-m)+nrm(P_['Rk']@V(-.62,.16,.55))*m)     # sumbu botol: dari dasar ke tutup
    W0=B+P_['Rd']@V(25*S,-15*S,-15*S); g=mulut-sb*(13.5)+V(1.0,-1.0,0); W=W0*(1-m)+g*m; jr=nrm(P_['Rd']@V(.75,.55,.05)*(1-m)+V(.10,1,.05)*m); jr=nrm(jr-sb*(jr@sb)); tl=nrm(np.cross(jr,sb))
    Rt=peta(r.L['R'].jari,r.L['R'].lintang,jr,sb*LINTANG['R']); P_['lengan']['R']=dict(ik=W-Rt@r_genggam(r,'R'),kutub=V(-.2,-1,-.75+.35*m),tangan=Rt,jari=GENGGAM); return P_
MULUT=dict(f=(11.0,3.0),m=(12.5,3.0),n=(10.6,-1.4)); LINTANG=dict(R=1,L=1)
def r_genggam(r,c):
    """pusat genggaman terhadap pergelangan (pose bawaan tangan)"""
    e=r.L[c]; return e.jari*8.3+e.telapak*2.6
@gerak('sorak',[K(.30,.02,b=1,h=0,a=.15),K(.24,.0,b=0,h=1,a=1),K(.24,.0,b=.55,h=0,a=1),K(.22,.35,b=.08,h=0,a=1),K(.26,.05,b=.35,h=0,a=.86),K(.26,.35,b=.08,h=0,a=1)],(-16,3),fps=30,pusat=lambda k:[k[0],k[1],0,0,91,28,36,91])
def _(r,P):
    b,h,a=float(P['b']),float(P['h']),float(P['a']); S=r.S; tk=b*17*S; P_=berdiri(r,pel=V(1.0+3*b,0,r.pinggul-1.2-tk+13*h),Rp=Ry(12*b),Rd=Ry(16*b-5*(1-b)*a),lebar=4+3*a,putar=12); P_['Rk']=Ry(8*b-14*(1-b)*a)
    for c,t in SISI.items():
        P_['kaki'][c]=dict(telapak_datar(r,c,0,4+3*a,12),kutub=V(1,.22*t,0))
        if h>.02: F=r.k(f'{c} Foot'); P_['kaki'][c]=dict(ik=V(F[0]-5*h*(1 if c=='R' else .3),F[1]+(4+3*a)*t,r.tumit+(13+(5 if c=='R' else 0))*h),kutub=V(1,.15*t,0),telapak=Rz(12*t)@Ry(28*h))
        ua=-62+124*a; fa=-50+(138)*a; U=P_['Rd']@dirf(ua,c,30*(1-a)+10); F_=P_['Rd']@dirf(fa,c,55*(1-a)+6); P_['lengan'][c]=lengan_arah(U,F_,c,eng=nrm(P_['Rd']@V(1,0,.2)),jari=KEPAL,bahu=.24+.10*a)
        P_['lengan'][c]['tangan']=r.R_tangan(c,nrm(F_),nrm(V(.9,-.45*t,0)))
    return P_
URUT=[g['id'] for g in G]
if __name__=='__main__':
    import sys,os,kemas_gerak as KG,time
    pilih=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='semua' else None; D=[g for g in G if not pilih or g['id'] in pilih]; t=time.time()
    PR=os.environ.get('PERAGA','f,m,n').split(',')
    for n,kk in (('f','wanita'),('m','pria'),('n','naya')):
        if n not in PR: continue
        r=Rangka(n); print('==',kk,vars(konst(r))); KG.kemas(r,D,f'web/gerak_{kk}.bin',log=(n==PR[0] or bool(pilih))); print(kk,os.path.getsize(f'web/gerak_{kk}.bin')//1024,'KB')
    print(len(D),'gerakan',round(time.time()-t,1),'detik')
