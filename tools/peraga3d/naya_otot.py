"""Peta otot Naya (dipakai badan dan baju, karena UV-nya sama) -> web/tex/n_badan_o.webp"""
import numpy as np, os
from PIL import Image
from masker import raster, bentuk, isi_tepi
from otot import OTOT
if __name__=='__main__':
    d=np.load('n.npz'); nm=[str(x) for x in d['nama_grup']]; a=np.r_[0,np.cumsum(d['grup'])]; i=nm.index('badan'); tri=d['tri'][a[i]:a[i+1]]; uk=768
    A,isi=raster(d['pos'],d['nor'],d['W'],d['uv'],tri,uk); S=bentuk('n',A); S[~isi]=0; o=np.argsort(-S,-1)[...,:2]; w=np.take_along_axis(S,o,-1); w=np.round(w*63)/63; o[w<.03]=0; w[w<.03]=0
    im=np.stack([o[...,0]*16+o[...,1],np.round(w[...,0]*255),np.round(w[...,1]*255)],-1).astype('u1'); im=isi_tepi(im,isi); Image.fromarray(im).save('web/tex/n_badan_o.webp',lossless=True,quality=90,method=6)
    print({OTOT[i]:int((S[...,i]>.5).sum()) for i in range(1,16)},os.path.getsize('web/tex/n_badan_o.webp')//1024,'KB')
