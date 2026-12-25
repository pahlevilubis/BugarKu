"""Lembar cek: python3 cek.py id,id,.. model keluar [fase..]"""
import sys
from rn import *
ids=sys.argv[1].split(','); model=sys.argv[2]; keluar=sys.argv[3]; fase=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else [0,.25,.5,.75]
W=int(sys.argv[5]) if len(sys.argv)>5 else 420; H_=int(sys.argv[6]) if len(sys.argv)>6 else 380; yaw=float(sys.argv[7]) if len(sys.argv)>7 else 0
with Perender() as s: lembar(s,[dict(model=model,id=i,t=t,yaw=yaw,kuatSorot=0) for i in ids for t in fase],len(fase),W,H_,keluar)
