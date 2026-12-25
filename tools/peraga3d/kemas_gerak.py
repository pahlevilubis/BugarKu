"""Hitung frame tiap gerakan lalu tulis berkas biner animasi."""
import numpy as np, struct
from rangka import *
def matriks_benda(b):
    M=np.zeros((3,4)); M[:,:3]=b.get('R',np.eye(3)); M[:,3]=b.get('t',(0,0,0)); return M
def hitung(r,g):
    """-> nf,fps,R[nf,nB,3,3],T[nf,nB,3], kotak"""
    kunci=g['kunci']; seg=[]; n=len(kunci)
    for i in range(n):
        a,b=kunci[i],kunci[(i+1)%n]
        if a.get('tahan',0)>0: seg.append((a,a,a['tahan']))
        if n>1 and b.get('dur',0)>0: seg.append((a,b,b['dur']))
    if not seg: seg=[(kunci[0],kunci[0],1.0)]
    tot=sum(s[2] for s in seg); fps=g.get('fps',15); nf=max(2,int(round(tot*fps))); Rs_=[];Ts=[]
    if n==4 and [q.get('q') for q in kunci]==[0,1,0,-1]: nf+=nf%2   # bergantian sisi: paruh pertama kanan, paruh kedua kiri
    for i in range(nf):
        t=i/nf*tot
        for a,b,d in seg:
            if t<=d+1e-9: break
            t-=d
        u=min(1,t/d); u=halus(u) if not g.get('lurus') else u
        P={k:np.asarray(a[k],float)+(np.asarray(b[k],float)-np.asarray(a[k],float))*u for k in a if k not in('dur','tahan')}
        P['_t']=i/nf*tot; P['_u']=u; P['_i']=[kunci.index(a),kunci.index(b)] if a is not b else [kunci.index(a)]*2
        pose=g['buat'](r,P); R,T=r.pecah(pose)
        if g.get('tempel'): T=T-np.array([0,0,r.kulit(R,T)[:,2].min()])
        Rs_.append(R);Ts.append(T)
    return nf,fps,np.array(Rs_),np.array(Ts)
def kuncir(r,Rs_,Ts,fps,alas=0.0):
    """ayunan kuncir: dua ruas digantung di belakang kepala, kena gravitasi, tidak menembus kepala/leher/punggung/lantai"""
    i1,i2,ih,inn,isp=IDX['Kuncir1'],IDX['Kuncir2'],IDX['Head'],IDX['Neck'],IDX['Spine2']; K=r.K
    from olah_mesh import KUNCIR
    a0=KUNCIR[0]; d1=KUNCIR[1]-KUNCIR[0]; d2=KUNCIR[2]-KUNCIR[1]; l1,l2=np.linalg.norm(d1),np.linalg.norm(d2); e1,e2=d1/l1,d2/l2; nf=len(Rs_)
    def bola(f):
        """bentuk badan: (titikA,titikB,jari-jari)"""
        R,T=Rs_[f],Ts[f]; g=lambda b,p:T[b]+R[b]@(np.array(p,float)-K[b])
        return g(ih,a0),R[ih],[(g(ih,(-4.6,0,71)),g(ih,(-3.4,0,70)),12.6),(g(inn,(-5.2,0,52)),g(inn,(-4.4,0,62)),8.6),(g(isp,(-3,-12.5,43.5)),g(isp,(-3,12.5,43.5)),11.8),(g(isp,(-1,-7,26)),g(isp,(-1,7,26)),12.6)]
    B=[bola(f) for f in range(nf)]; sub=max(4,int(np.ceil(120/fps))); dt=1/(fps*sub); lantai=2.6
    p0,RH,_=B[0]; miring=RH@np.array([0,0,1.0]); arah0=nrm(RH@e1+np.array([0,0.35 if miring[2]<0.45 else 0.02,0])); x1=p0+arah0*l1; x2=x1+arah0*l2; v1=np.zeros(3); v2=np.zeros(3); out=[None]*nf
    def keluar(x,bt,rad_):
        for A,C,q in bt:
            ab=C-A; t=np.clip((x-A)@ab/max(ab@ab,1e-9),0,1); c=A+ab*t; d=x-c; n=np.linalg.norm(d); m=q+rad_
            if n<m: x=c+d/max(n,1e-6)*m
        if x[2]<lantai: x=np.array([x[0],x[1],lantai])
        return x
    put=max(3,int(np.ceil(5.0*fps/nf)))
    for ul in range(put):
        for f in range(nf):
            A,C=B[f],B[(f+1)%nf]
            if ul==put-1: out[f]=(x1.copy(),x2.copy())
            for s_ in range(sub):
                u=(s_+1)/sub; p0=A[0]+(C[0]-A[0])*u; RH=A[1] if u<.5 else C[1]; bt=[(a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,a[2]) for a,c in zip(A[2],C[2])]
                pre=RH@e1; g=np.array([0,0,-981.0]); w1=v1+dt*(g*0.75+(p0+pre*l1-x1)*170-v1*7.0); w2=v2+dt*(g-v2*5.0); y1=x1+w1*dt; y2=x2+w2*dt
                for _ in range(4):
                    y1=p0+nrm(y1-p0)*l1; 
                    # ikatan rambut: sudut terbatas terhadap arah bawaan
                    dd=nrm(y1-p0); cs=dd@pre
                    if cs<0.05: ax=nrm(dd-pre*cs); y1=p0+(pre*0.05+ax*np.sqrt(1-0.0025))*l1
                    y1=keluar(y1,bt[1:],2.0); y2=keluar(y2,bt,1.6); y2=y1+nrm(y2-y1)*l2
                v1=(y1-x1)/dt; v2=(y2-x2)/dt; n1,n2=np.linalg.norm(v1),np.linalg.norm(v2); v1*=min(1,220/max(n1,1e-6)); v2*=min(1,320/max(n2,1e-6)); x1,x2=y1,y2
    # haluskan sambungan putaran & getaran kecil
    X1=np.array([o[0] for o in out]); X2=np.array([o[1] for o in out])
    if nf>=8:
        for _ in range(2 if fps<=15 else 3): X1=(np.roll(X1,1,0)+2*X1+np.roll(X1,-1,0))/4; X2=(np.roll(X2,1,0)+2*X2+np.roll(X2,-1,0))/4
    for f in range(nf):
        p0,RH,_=B[f]; q1=nrm(X1[f]-p0); R1=rot_min(RH@e1,q1)@RH; q2=nrm(X2[f]-(p0+q1*l1)); R2=rot_min(R1@e2,q2)@R1
        Rs_[f][i1]=R1; Ts[f][i1]=p0; Rs_[f][i2]=R2; Ts[f][i2]=p0+R1@d1
    return Rs_,Ts
from numba import njit
@njit(cache=True)
def _simulasi(p0,RH,cap,rad_,x,lokal,panj,kaku,imbang,sub,dt,put,lantai,jr,samp,bid):
    """rantai 6 ruas: gravitasi relatif (bentuk bawaan seimbang saat kepala tegak), pegas bentuk, tabrakan kapsul & lantai"""
    nf=len(p0); n=len(panj); v=np.zeros((n,3)); out=np.zeros((nf,n,3)); G=np.array([0.0,0.0,-981.0])
    for ul in range(put):
        for f in range(nf):
            g=(f+1)%nf
            if ul==put-1: out[f]=x
            for s in range(sub):
                u=(s+1)/sub; P=p0[f]+(p0[g]-p0[f])*u; R=RH[f]+(RH[g]-RH[f])*u; C=cap[f]+(cap[g]-cap[f])*u; up=R[2,2]; rebah=min(1.0,max(0.0,(0.80-up)/0.55)); y=np.empty((n,3))
                sebelum=P; arah=R
                for i in range(n):
                    tuju=P+R@lokal[i] if i<2 else sebelum+(R@(lokal[i]-lokal[i-1]))
                    gr=G-R@G*(imbang[i]*(1.0-0.65*rebah)); gr[1]+=samp*rebah*560.0; a=gr*0.85+(tuju-x[i])*(kaku[i]*(1.0-0.93*rebah))-v[i]*(7.5-0.4*i); y[i]=x[i]+(v[i]+a*dt)*dt; sebelum=x[i]
                for it in range(5):
                    q=P
                    for i in range(n):
                        d=y[i]-q; y[i]=q+d/max(np.sqrt((d*d).sum()),1e-6)*panj[i]
                        for c in range(len(rad_)):
                            if i==0 and c==0: continue
                            A=C[c,0]; ab=C[c,1]-A; t=min(1.0,max(0.0,((y[i]-A)*ab).sum()/max((ab*ab).sum(),1e-9))); e=y[i]-A-ab*t; l=np.sqrt((e*e).sum()); m=rad_[c]+jr[i]
                            if l<m: y[i]=y[i]+e/max(l,1e-6)*(m-l)
                        if y[i,2]<lantai: y[i,2]=lantai
                        if bid[3]>-900:
                            jd=y[i,0]*bid[0]+y[i,1]*bid[1]-bid[3]
                            if jd<jr[i]*0.8: y[i,0]+=bid[0]*(jr[i]*0.8-jd); y[i,1]+=bid[1]*(jr[i]*0.8-jd)
                        # batas tekuk antar ruas
                        if i>0:
                            r0=q-(P if i==1 else y[i-2]); r0=r0/max(np.sqrt((r0*r0).sum()),1e-6); d=y[i]-q; dl=max(np.sqrt((d*d).sum()),1e-6); d=d/dl; cs=(d*r0).sum()
                            if cs<0.35: ax=d-r0*cs; ax=ax/max(np.sqrt((ax*ax).sum()),1e-6); y[i]=q+(r0*0.35+ax*0.9367)*panj[i]
                        q=y[i]
                for i in range(n):
                    w=(y[i]-x[i])/dt; l=np.sqrt((w*w).sum()); 
                    if l>300: w=w*300/l
                    v[i]=w; x[i]=y[i]
    return out
RANTAI=['Kuncir1','Kuncir2','Kuncir3','Kuncir4','Kuncir5','Kuncir6']
def kuncir_naya(r,Rs_,Ts,fps,alas=0.0,bid=(0.,0.,0.,-999.)):
    ix=[IDX[q] for q in RANTAI]; ih,inn,isp,isb=IDX['Head'],IDX['Neck'],IDX['Spine2'],IDX['Spine']; K=r.K; ti=np.vstack([K[ix],r.d['ujung_kuncir'][None]]); d=np.diff(ti,axis=0); panj=np.linalg.norm(d,axis=1); lokal=ti[1:]-ti[0]; nf=len(Rs_)
    hz=K[ih][2]-50.2; zt=lambda z:K[isb][2]+(z-K[isb][2])*1.10; bentuk=[(ih,(-1.9,0,61.5+hz),(-1.9,0,59.5+hz),11.0),(inn,(-3.4,0,44+hz),(-2.4,0,53+hz),5.4),(isp,(-1.0,-9.5,zt(37.0)),(-1.0,9.5,zt(37.0)),6.2),(isp,(.6,-6,zt(27)),(.6,6,zt(27)),8.0),(isb,(1.4,-4,zt(13)),(1.4,4,zt(13)),7.4),(0,(.5,-6,-3),(.5,6,-3),10.6)]
    cap=np.zeros((nf,len(bentuk),2,3)); p0=np.zeros((nf,3))
    for f in range(nf):
        p0[f]=Ts[f][ih]+Rs_[f][ih]@(ti[0]-K[ih])
        for c,(b,a_,b_,q) in enumerate(bentuk):
            for e,p in enumerate((a_,b_)): cap[f,c,e]=Ts[f][b]+Rs_[f][b]@(np.array(p,float)-K[b])
    RH=Rs_[:,ih].copy(); sub=max(6,int(np.ceil(150/fps))); x0=p0[0]+lokal@RH[0].T; x0[:,1]+=.6*np.arange(1,7)*(abs(RH[0][2,2])<.6)
    X=_simulasi(p0,RH,cap,np.array([b[3] for b in bentuk]),x0.copy(),lokal,panj,np.array([420.,170.,48.,12.,4.,0.]),np.array([1.0,.90,.50,.15,0.,0.]),sub,1/(fps*sub),max(3,int(np.ceil(6.0*fps/nf))),2.4,np.array([1.5,2.6,3.4,3.4,2.8,1.4]),1.0,np.array(bid,float))
    if nf>=8:
        for _ in range(2): X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    e=d/panj[:,None]; el={s:nrm(np.array([-.6,1.6*t,-15.5])) for s,t in (('L',1),('R',-1))}
    for f in range(nf):
        Rp=RH[f]; q=p0[f]
        for i in range(6): u=nrm(X[f,i]-q); Rp=rot_min(Rp@e[i],u)@Rp; Rs_[f][ix[i]]=Rp; Ts[f][ix[i]]=q; q=q+Rp@d[i]
    # helai samping: ikut gravitasi sedikit, tertinggal sedikit di belakang gerak kepala
    for s,t in (('L',1),('R',-1)):
        i=IDX[f'Poni{s}']; tj=np.zeros((nf,3))
        for f in range(nf):
            R=RH[f]; g=R.T@np.array([0,0,-1.0]); g[0]=max(g[0],-.12); g[1]=max(g[1]*t,-.05)*t; tj[f]=nrm(el[s]*1.0+g*.62)
        geser=int(round(.10*fps)); tj=nrm((tj+np.roll(tj,geser,0)+np.roll(tj,2*geser,0))/3)
        for f in range(nf): Rs_[f][i]=RH[f]@rot_min(el[s],tj[f]); Ts[f][i]=Ts[f][ih]+RH[f]@(K[i]-K[ih])
    return Rs_,Ts
def kemas(r,daftar,keluar,log=True):
    nB=r.nB; out=[]; info={}; dm=np.array([r.tulang[i] for i in r.dom]); bdn=~np.char.startswith(dm,'Kuncir') if r.nama=='n' else np.ones(len(dm),bool); bkt=~np.isin(dm,['Kuncir3','Kuncir4','Kuncir5','Kuncir6'])
    for g in daftar:
        nf,fps,R,T=hitung(r,g); alas=g.get('alas',0)
        if r.nama=='f': R,T=kuncir(r,R,T,fps)
        dd=[b for b in g.get('benda',lambda r:[])(r) if b['mesh']==2]; bid=(0.,0.,0.,-999.)
        if r.nama=='n' and dd: n_=np.asarray(dd[0].get('R',np.eye(3)))[:,0]; t_=np.asarray(dd[0].get('t',(0,0,0)),float); bid=(-n_[0],-n_[1],0.,-float(n_@t_))      # sumbu x dinding menghadap ke belakang dinding
        if r.nama=='n': R,T=kuncir_naya(r,R,T,fps,alas,bid)
        # rotasi lokal -> kuaternion
        Q=np.zeros((nf,nB,4))
        for f in range(nf):
            for b in range(nB):
                p=r.induk[b]; L=R[f,b] if p<0 else R[f,p].T@R[f,b]; q=kuat(L)
                if f and q@Q[f-1,b]<0: q=-q
                Q[f,b]=q
        beda=np.abs(Q-Q[:1]).max((0,2)); gerak=beda>0.0015
        T0=T[:,0]+np.array([0,0,alas]); 
        # kotak batas dari kulit
        lo=np.full(3,1e9);hi=-lo; rendah=[]
        for f in range(0,nf,max(1,nf//12)):
            V_=r.kulit(R[f],T[f])+np.array([0,0,alas]); lo=np.minimum(lo,V_[bkt].min(0)); hi=np.maximum(hi,V_[bkt].max(0)); rendah.append((V_[bdn,2].min()-alas,r.tulang[r.dom[bdn][V_[bdn,2].argmin()]]))
        for b in g.get('benda',lambda r:[])(r):
            if b['mesh']==4: lo=np.minimum(lo,np.array(b['t'])-np.array([20,46,0])); hi=np.maximum(hi,np.array(b['t'])+np.array([20,46,45]))
            if b['mesh']==1: lo=np.minimum(lo,np.array(b['t'])-22); hi=np.maximum(hi,np.array(b['t'])+np.array([22,22,86 if b.get('tinggi',True) else 45]))
        rendah.sort(); lo[2]=min(lo[2],0); kam=np.r_[g['kamera'],(lo+hi)/2,(hi-lo)/2]
        if 'pusat' in g: kam=np.array(g['pusat'](kam) ,float)
        benda=[dict(b) for b in g.get('benda',lambda r:[])(r)]
        if g.get('matras'):
            y=g['matras']=='y'; j=1 if y else 0; pj=np.clip(hi[j]-lo[j]+g.get('sisa',24),150,206)/186; tg=(lo+hi)/2; Rm=np.diag([pj,1,1]); benda.insert(0,dict(mesh=0,R=Rz(90)@Rm if y else Rm,t=(g.get('geser_matras',0) if y else tg[0],tg[1] if y else 0,0)))
        info[g['id']]=dict(nf=nf,fps=fps,rendah=(rendah[0][0],rendah[-1][0]),lo=lo,hi=hi,gerak=int(gerak.sum()))
        if log or rendah[0][0]<-1.0: print(f"{g['id']:22s} nf={nf:3d} fps={fps} tulang gerak={int(gerak.sum()):2d} titik terendah {rendah[0][0]:6.1f} ({rendah[0][1]}) .. {rendah[-1][0]:6.1f}")
        idb=g['id'].encode(); b=bytes([len(idb)])+idb; b+=b'\0'*((4-len(b)%4)%4)
        b+=struct.pack('<HHHH',nf,fps,len(benda),int(gerak.sum()))+kam.astype('<f4').tobytes()
        for q in benda: b+=struct.pack('<hh',q['mesh'],IDX[q['tulang']] if q.get('tulang') else -1)+matriks_benda(q).astype('<f4').tobytes()
        b+=gerak.astype('u1').tobytes()+b'\0'*((4-nB%4)%4)
        a=np.round(T0*100).astype('<i2').tobytes(); b+=a+b'\0'*((4-len(a)%4)%4)
        q16=np.round(Q*32767).astype('<i2'); b+=q16[0][~gerak].tobytes()+q16[:,gerak].tobytes(); assert len(b)%4==0; out.append(b)
    with open(keluar,'wb') as f: f.write(b'BPG1'+struct.pack('<II',len(out),nB)); [f.write(b) for b in out]
    return info
