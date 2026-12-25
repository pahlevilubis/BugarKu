"""Gambar kecil transparan tiap gerakan untuk daftar latihan -> web/mini/{n,w,p}_<id>.webp   [id,id,..] [model,model,..]"""
import sys,os,numpy as np,cv2
from rn import *
WAKIL=dict(push_up=.30,push_up_lutut=.28,push_up_dinding=.42,incline_push_up=.30,pike_push_up=0,putar_lengan=.28,dips_kursi=.5,push_up_diamond=.28,plank_naik_turun=.25,curl_botol=.5,tinju=.25,superman=.5,bird_dog=.33,good_morning=.55,crunch=.5,plank=0,mountain_climber=0,leg_raise=.40,bicycle_crunch=0,dead_bug=.25,plank_samping=0,flutter_kick=0,side_crunch_berdiri=.33,squat=.55,lunge=.5,glute_bridge=.5,wall_sit=0,jinjit=.5,side_lunge=.25,donkey_kick=.5,squat_jump=.5,jumping_jack=.5,step_jack=.25,jalan_di_tempat=.5,high_knees=.5,butt_kicks=.5,burpee=.74,regang_leher=.25,regang_bahu=.25,regang_trisep=.25,cobra=.5,child_pose=.5,regang_bungkuk=.5,regang_paha=.5,regang_samping=.25,peluk_lutut=.25,regang_dada=.5,diam=0,sapa=.17,semangat=.3,minum=.62,sorak=.2)
DEKAT={'regang_leher','regang_bahu','regang_trisep','regang_dada'}
SENYUM=[[2,.5],[7,.4]]; GEMBIRA=[[3,.8],[7,.85]]; TENANG=[[2,.6],[7,.55],[0,.97]]; TERPEJAM={'regang_leher','regang_bungkuk','child_pose','peluk_lutut','regang_samping'}
def muka(id): return GEMBIRA if id in('sapa','semangat','sorak') else TENANG if id in TERPEJAM else SENYUM
def ambil(s,**k):
    a=np.array(s(w=1200,h=1200,transparan=True,png=True,kuatSorot=0,tebalGaris=.0030,morf=muka(k['id']),**k).convert('RGBA')).astype('f4'); return a   # warna masih dikalikan alfa (hasil MSAA)
def mini(s,model,id,uk=420):
    t=WAKIL[id]; B=ambil(s,model=model,id=id,t=t,sembunyi=[2]); al=B[...,3]
    ys,xs=np.where(al>90); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    if id in DEKAT: x0,x1,y0,y1=0,1200,0,1200
    A=ambil(s,model=model,id=id,t=t) if id in('push_up_dinding','wall_sit') else B
    sisi=max(x1-x0,y1-y0)*(1.0 if id in DEKAT else 1.07); cx=(x0+x1)/2; cy=(y0+y1)/2
    M=np.array([[sisi/uk,0,cx-sisi/2],[0,sisi/uk,cy-sisi/2]]); f=cv2.INTER_AREA
    def pot(I):
        k=max(1,int(round(sisi/uk*2))); T=np.array([[1,0,-(cx-sisi/2)],[0,1,-(cy-sisi/2)]],'f8'); n=int(round(sisi)); return cv2.resize(cv2.warpAffine(I,T,(n,n),flags=cv2.INTER_LINEAR),(uk,uk),interpolation=f)
    P=pot(A)
    if A is not B:
        bd=pot(B)[...,3]/255; g=np.linspace(-1,1,uk); X,Y=np.meshgrid(g,g); r=np.maximum(np.abs(X),np.abs(Y)); pd=np.clip((1-r)/.30,0,1); pd=pd*pd*(3-2*pd); m=np.maximum(np.clip(bd*1.2,0,1),pd); P=P*m[...,None]
    if id in DEKAT:   # badan terpotong bawah: pudar halus
        g=np.arange(uk)/uk; pd=np.clip((1-g)/.10,0,1); P=P*pd[:,None,None]
    a=P[...,3:4]; rgb=np.where(a>1,P[...,:3]*255/np.maximum(a,1),0).clip(0,255); return Image.fromarray(np.dstack([rgb,a]).round().astype('u1'),'RGBA')
if __name__=='__main__':
    ids=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='semua' else list(WAKIL); md=sys.argv[2].split(',') if len(sys.argv)>2 else ['naya','wanita','pria']; os.makedirs('web/mini',exist_ok=True); tot=0
    with Perender() as s:
        for m in md:
            k=dict(naya='n',wanita='w',pria='p')[m]
            for i in ids: f=f'web/mini/{k}_{i}.webp'; mini(s,m,i).save(f,quality=84,alpha_quality=85,method=6); tot+=os.path.getsize(f)
    print(len(ids)*len(md),'gambar',tot//1024,'KB')
