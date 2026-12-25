"""
Rapikan mesh: kurangi tulang (wajah -> kepala), tambah tulang puntir (lengan atas, lengan bawah, paha),
gabungkan titik unik (posisi+uv+normal), simpan ke <nama>.npz siap pakai.
"""
import numpy as np, sys

TULANG = ['Pelvis','Spine','Spine1','Spine2','Neck','Head']
for s in 'LR':
    TULANG += [f'{s} Clavicle', f'{s} UpperArmA', f'{s} UpperArm', f'{s} Forearm', f'{s} ForearmT', f'{s} Hand']
    for j in range(5):
        TULANG += [f'{s} Finger{j}', f'{s} Finger{j}1', f'{s} Finger{j}2']
for s in 'LR':
    TULANG += [f'{s} ThighA', f'{s} Thigh', f'{s} Calf', f'{s} Foot', f'{s} Toe0']
TULANG += ['Kuncir1','Kuncir2']
IDX = {n:i for i,n in enumerate(TULANG)}
# tulang tambahan Naya (peraga anime): kuncir panjang 6 ruas dan helai rambut samping
EKSTRA = ['Kuncir3','Kuncir4','Kuncir5','Kuncir6','PoniL','PoniR']
IDX.update({n:len(TULANG)+i for i,n in enumerate(EKSTRA)})
KUNCIR = np.array([[-13.4,0,60.6],[-17.0,0,50.0],[-20.6,0,39.5]])   # pangkal, tengah, ujung (peraga wanita)

INDUK = {'Pelvis':None,'Spine':'Pelvis','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for s in 'LR':
    INDUK.update({f'{s} Clavicle':'Spine2', f'{s} UpperArmA':f'{s} Clavicle', f'{s} UpperArm':f'{s} Clavicle',
                  f'{s} Forearm':f'{s} UpperArm', f'{s} ForearmT':f'{s} Forearm', f'{s} Hand':f'{s} Forearm',
                  f'{s} ThighA':'Pelvis', f'{s} Thigh':'Pelvis', f'{s} Calf':f'{s} Thigh', f'{s} Foot':f'{s} Calf', f'{s} Toe0':f'{s} Foot'})
    for j in range(5):
        INDUK[f'{s} Finger{j}'] = f'{s} Hand'
        INDUK[f'{s} Finger{j}1'] = f'{s} Finger{j}'
        INDUK[f'{s} Finger{j}2'] = f'{s} Finger{j}1'

INDUK.update({'Kuncir1':'Head','Kuncir2':'Kuncir1','Kuncir3':'Kuncir2','Kuncir4':'Kuncir3','Kuncir5':'Kuncir4','Kuncir6':'Kuncir5','PoniL':'Head','PoniR':'Head'})

def halus(a,b,x):
    t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

def olah(nama):
    d = np.load(f'{nama}_mentah.npz')
    co, W0, names, head0 = d['co'], d['W'], [str(x) for x in d['names']], d['head']
    ni = {n:i for i,n in enumerate(names)}
    n = len(co)
    W = np.zeros((n, len(TULANG)))
    kepala = np.zeros((len(TULANG),3))
    for t in TULANG:
        if t.startswith('Kuncir'): kepala[IDX[t]] = KUNCIR[int(t[-1])-1]; continue
        asal = t.replace('UpperArmA','UpperArm').replace('ForearmT','Forearm').replace('ThighA','Thigh')
        kepala[IDX[t]] = head0[ni[asal]]
    for i,nm in enumerate(names):
        if nm in IDX: W[:,IDX[nm]] += W0[:,i]
        else: W[:,IDX['Head']] += W0[:,i]     # tulang wajah
    # bagi bobot untuk tulang puntir
    for s in 'LR':
        a = head0[ni[f'{s} UpperArm']]; b = head0[ni[f'{s} Forearm']]; c = head0[ni[f'{s} Hand']]
        def t_sepanjang(p,q):
            ax = q-p; return ((co-p)@ax)/(ax@ax)
        w = W[:,IDX[f'{s} UpperArm']].copy(); t = halus(0.05,0.85,t_sepanjang(a,b))
        W[:,IDX[f'{s} UpperArmA']] = w*(1-t); W[:,IDX[f'{s} UpperArm']] = w*t
        w = W[:,IDX[f'{s} Forearm']].copy(); t = halus(0.15,0.95,t_sepanjang(b,c))
        W[:,IDX[f'{s} ForearmT']] = w*t; W[:,IDX[f'{s} Forearm']] = w*(1-t)
        a = head0[ni[f'{s} Thigh']]; b = head0[ni[f'{s} Calf']]
        w = W[:,IDX[f'{s} Thigh']].copy(); t = halus(0.05,0.8,t_sepanjang(a,b))
        W[:,IDX[f'{s} ThighA']] = w*(1-t); W[:,IDX[f'{s} Thigh']] = w*t
    if nama == 'f':
        lv_,tl_,tm_ = d['lv'],d['tl'],d['tm']; ramb = np.zeros(n,bool); ramb[lv_[tl_[tm_==2]].ravel()] = True; kpl = np.zeros(n,bool); kpl[lv_[tl_[tm_==1]].ravel()] = True
        ekor = (co[:,2]<61.2) & (co[:,0]<-11.0) & (ramb | (kpl & (co[:,0] < -11.9-np.clip(58-co[:,2],0,30)*0.10)))
        print('titik kuncir', ekor.sum())
        w1 = 1-halus(56.5,61.0,co[:,2]); w2 = 1-halus(46.0,54.0,co[:,2])
        W[ekor] *= 0; W[ekor,IDX['Head']] = (1-w1)[ekor]; W[ekor,IDX['Kuncir1']] = (w1*(1-w2))[ekor]; W[ekor,IDX['Kuncir2']] = (w1*w2)[ekor]
    # empat pengaruh terbesar
    o = np.argsort(-W,axis=1)[:,:4]
    bw = np.take_along_axis(W,o,1); buang = 1-bw.sum(1); bw /= bw.sum(1,keepdims=True)
    print(nama,'bobot terbuang maks', buang.max().round(3), 'rata', buang.mean().round(5))
    # titik unik
    lv,uv,no,tl,tm = d['lv'],d['uv'],d['no'],d['tl'],d['tm']
    kunci = np.c_[lv, np.round(uv*8192).astype(int), np.round(no*40).astype(int)]
    u, first, inv = np.unique(kunci, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    v = lv[first]
    pos = co[v]; nor = no[first]; UV = uv[first].copy(); UV[:,1] = 1-UV[:,1]
    tri = inv[tl]
    order = np.argsort(tm, kind='stable'); tri = tri[order]; tmo = tm[order]
    jml = [int((tmo==k).sum()) for k in range(len(d['mats']))]
    np.savez_compressed(f'{nama}.npz', pos=pos.astype('f4'), nor=nor.astype('f4'), uv=UV.astype('f4'), tri=tri.astype('i4'),
                        grup=np.array(jml), bi=o[v].astype('u1'), bw=bw[v].astype('f4'), kepala=kepala, asal=v,
                        W=W[v].astype('f4'), tulang=np.array(TULANG), induk=np.array([IDX[INDUK[t]] if INDUK[t] else -1 for t in TULANG]))
    print(nama,'titik',len(pos),'segitiga',len(tri),'per material',jml,'tulang',len(TULANG),'uv',UV.min(0),UV.max(0))

if __name__ == '__main__':
    olah('f'); olah('m')
