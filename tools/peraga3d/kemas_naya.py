"""n.npz -> web/naya.bin (BPM3): seperti BPM2, ditambah lebar garis tepi (n.w), jenis tiap kelompok, dan morf muka."""
import numpy as np, struct, os
JENIS=dict(badan=0,baju=1,lain=2,muka=3,rambut=4,bagian_muka=5); URUT=['badan','baju','lain','muka','rambut','bagian_muka']
def kemas(keluar='web/naya.bin'):
    d=np.load('n.npz'); P,N,U=d['pos'],d['nor'],d['uv']; n=len(P); assert n<65536; lo,hi=P.min(0)-.01,P.max(0)+.01; ulo,uhi=U.min(0),U.max(0)
    q=np.round((P-lo)/(hi-lo)*65535).astype('<u2'); uq=np.round((U-ulo)/(uhi-ulo)*65535).astype('<u2'); nq=np.clip(np.round(N*127),-127,127).astype('i1'); bq=np.round(d['bw']*255).astype(int); bq[:,0]+=255-bq.sum(1)
    v=np.zeros(n,dtype=[('p','<u2',3),('x','<u2'),('n','i1',4),('u','<u2',2),('b','u1',4),('w','u1',4)]); v['p']=q; v['n'][:,:3]=nq; v['n'][:,3]=np.round(np.clip(d['lebar'],0,1)*127); v['u']=uq; v['b']=d['bi']; v['w']=bq.astype('u1'); assert v.dtype.itemsize==24
    nm=[str(x) for x in d['nama_grup']]; a=np.r_[0,np.cumsum(d['grup'])]; tri=[d['tri'][a[nm.index(u)]:a[nm.index(u)+1]] for u in URUT]; k=d['kepala'].astype('<f4'); ind=d['induk'].astype('i1'); mf=d['morf']; nM=mf.shape[1]; sk=np.maximum(np.abs(mf).max((1,2)),1e-6)
    with open(keluar,'wb') as f:
        f.write(b'BPM3'+struct.pack('<IIII',n,sum(len(t) for t in tri)*3,len(k),len(tri))); f.write(np.r_[lo,hi-lo,ulo,uhi-ulo].astype('<f4').tobytes()); f.write(np.array([[len(t)*3,JENIS[u]] for t,u in zip(tri,URUT)],'<u4').tobytes())
        f.write(k.tobytes()); f.write(ind.tobytes()+b'\0'*((4-len(ind)%4)%4)); f.write(v.tobytes()); t=np.concatenate(tri).astype('<u2').tobytes(); f.write(t+b'\0'*((4-len(t)%4)%4))
        f.write(struct.pack('<II',len(mf),nM)); f.write(sk.astype('<f4').tobytes()); m=np.zeros((len(mf),nM,4),'i1'); m[...,:3]=np.round(mf/sk[:,None,None]*127); f.write(m.tobytes())
    print(keluar,os.path.getsize(keluar)//1024,'KB','morf',[str(x) for x in d['nama_morf']])
if __name__=='__main__': kemas()
