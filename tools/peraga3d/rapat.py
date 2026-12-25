"""lembar rapat: python3 rapat.py model keluar kolom W H id:t,t,t ..."""
import sys
from rn import *
m,keluar,kol,W,H_=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); sp=[]
for a in sys.argv[6:]:
    q=a.split(':'); 
    for t in q[1].split(','): sp.append(dict(model={'w':'wanita','p':'pria','n':'naya'}[m],id=q[0],t=float(t),kuatSorot=0,**({'yaw':float(q[2])} if len(q)>2 else {})))
with Perender() as s: lembar(s,sp,kol,W,H_,keluar)
