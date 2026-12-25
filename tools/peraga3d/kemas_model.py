"""Tulis model ke berkas biner ringkas (dibaca app Android & pratinjau web)."""
import numpy as np, struct, sys
def kemas(nama, keluar):
    d=np.load(f'{nama}.npz'); P,N,U=d['pos'],d['nor'],d['uv']
    n=len(P); lo,hi=P.min(0)-0.01,P.max(0)+0.01; ulo,uhi=U.min(0),U.max(0)
    q=np.round((P-lo)/(hi-lo)*65535).astype('<u2'); uq=np.round((U-ulo)/(uhi-ulo)*65535).astype('<u2')
    nq=np.clip(np.round(N*127),-127,127).astype('i1'); bq=np.round(d['bw']*255).astype(int); bq[:,0]+=255-bq.sum(1); bq=bq.astype('u1')
    v=np.zeros(n,dtype=[('p','<u2',3),('x','<u2'),('n','i1',4),('u','<u2',2),('b','u1',4),('w','u1',4)])
    v['p']=q; v['n'][:,:3]=nq; v['u']=uq; v['b']=d['bi']; v['w']=bq
    assert v.dtype.itemsize==24
    g=d['grup']; k=d['kepala'].astype('<f4'); ind=d['induk'].astype('i1')
    with open(keluar,'wb') as f:
        f.write(b'BPM2'+struct.pack('<IIII',n,len(d['tri'])*3,len(k),len(g)))
        f.write(np.r_[lo,hi-lo,ulo,uhi-ulo].astype('<f4').tobytes())
        f.write(np.array([int(x)*3 for x in g],'<u4').tobytes())
        f.write(k.tobytes()); f.write(ind.tobytes()+b'\0'*((4-len(ind)%4)%4))
        f.write(v.tobytes()); f.write(d['tri'].astype('<u2').tobytes())
    import os; print(keluar,os.path.getsize(keluar)//1024,'KB')
if __name__=='__main__':
    kemas('f','web/wanita.bin'); kemas('m','web/pria.bin')
