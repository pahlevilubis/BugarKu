"""Salin aset peraga ke app/src/main/assets/peraga."""
import os,shutil
SINI=os.path.dirname(os.path.abspath(__file__)); TUJU=os.path.join(SINI,'..','..','app','src','main','assets','peraga')
shutil.rmtree(TUJU,ignore_errors=True); os.makedirs(TUJU)
W=os.path.join(SINI,'web')
for f in ('naya.bin','wanita.bin','pria.bin','gerak_naya.bin','gerak_wanita.bin','gerak_pria.bin','benda.bin'): shutil.copy(os.path.join(W,f),TUJU)
for d,s in (('tex','tex'),('shader','shader'),('mini','mini')): shutil.copytree(os.path.join(W,s),os.path.join(TUJU,d))
for f in ('LISENSI-ROCKETBOX.txt','LISENSI-VROID.txt'): shutil.copy(os.path.join(SINI,f),TUJU)
tot=sum(os.path.getsize(os.path.join(a,b)) for a,_,c in os.walk(TUJU) for b in c); print('aset peraga',tot//1024,'KB')
