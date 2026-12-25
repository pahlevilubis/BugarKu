"""
Ambil badan & muka dasar dari model VRoid "HairSample_Female" (CC0, pixiv VRoid Project), ubah ke koordinat BugarKu
(+X depan, +Y kiri, +Z atas, cm, panggul di 0) dan ke 60 tulang yang sama dengan peraga lain -> naya_dasar.npz.
  VRM=berkas.vrm python3 naya_dasar.py
"""
import numpy as np, os
from naya_glb import Glb
from olah_mesh import TULANG, IDX
PETA={'C_Hips':'Pelvis','C_Spine':'Spine','C_Chest':'Spine1','C_UpperChest':'Spine2','C_Neck':'Neck','C_Head':'Head'}
for s in 'LR':
    PETA.update({f'{s}_Shoulder':f'{s} Clavicle',f'{s}_UpperArm':f'{s} UpperArm',f'{s}_LowerArm':f'{s} Forearm',f'{s}_Hand':f'{s} Hand',f'{s}_UpperLeg':f'{s} Thigh',f'{s}_LowerLeg':f'{s} Calf',f'{s}_Foot':f'{s} Foot',f'{s}_ToeBase':f'{s} Toe0'})
    for j,n in enumerate(('Thumb','Index','Middle','Ring','Little')):
        for k in (1,2,3): PETA[f'{s}_{n}{k}']=f'{s} Finger{j}'+('' if k==1 else str(k-1))
def ubah(P): return np.c_[-P[:,2],-P[:,0],P[:,1]]
def tulang_asal(g,i):
    """tulang BugarKu untuk simpul i (tulang ayun ikut induknya)"""
    while i>=0:
        n=g.nama[i]
        if n.startswith('J_Bip_') and n[6:] in PETA: return PETA[n[6:]]
        i=g.induk[i]
    return 'Pelvis'
MORF=dict(kedip=['EYE_Close'],mata_senyum=['EYE_Joy'],senyum=['MTH_Fun'],gembira=['MTH_Joy'],a=['MTH_A'],o=['MTH_O'],alis_naik=['BRW_Surprised'],alis_senyum=['BRW_Joy'],alis_tekad=['BRW_Angry'],kecil=['MTH_Down'],kedip_L=['EYE_Close_L'],kedip_R=['EYE_Close_R'])
def ambil(vrm):
    g=Glb(vrm); j=g.j; out={}; K=np.zeros((len(TULANG),3)); T={}
    for i,n in enumerate(g.nama):
        if n.startswith('J_Bip_') and n[6:] in PETA: T[PETA[n[6:]]]=ubah(g.dunia[i][:3,3][None]*100)[0]
    asal=T['Pelvis'].copy()
    for t in TULANG:
        if t.startswith('Kuncir'): continue
        K[IDX[t]]=T[t.replace('UpperArmA','UpperArm').replace('ForearmT','Forearm').replace('ThighA','Thigh')]-asal
    out['K']=K; print('panggul setinggi',asal[2].round(2))
    for mi,m in enumerate(j['meshes']):
        if 'Hair' in m['name']: continue
        node=[i for i,q in enumerate(j['nodes']) if q.get('mesh')==mi][0]; sk=j['skins'][j['nodes'][node]['skin']]; jo=sk['joints']; IB=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        M=np.array([g.dunia[a]@b for a,b in zip(jo,IB)]); a=m['primitives'][0]['attributes']; P=g.acc(a['POSITION']).astype(float); N=g.acc(a['NORMAL']).astype(float); U=g.acc(a['TEXCOORD_0']).astype(float); J=g.acc(a['JOINTS_0']).astype(int); W=g.acc(a['WEIGHTS_0']).astype(float); W/=np.maximum(W.sum(1,keepdims=True),1e-9)
        def kulit(P,w=1.0): return np.einsum('nk,nkij,nj->ni',W,M[J],np.c_[P,np.full(len(P),w)])[:,:3]
        Q=ubah(kulit(P)*100)-asal; NQ=ubah(kulit(N,0.0)); NQ/=np.maximum(np.linalg.norm(NQ,axis=1,keepdims=True),1e-9)
        B=np.zeros((len(P),len(TULANG))); 
        for k in range(4):
            for jj in range(len(jo)): 
                s_=J[:,k]==jj
                if s_.any(): B[s_,IDX[tulang_asal(g,jo[jj])]]+=W[s_,k]
        nm='muka' if 'Face' in m['name'] else 'badan'; out[nm+'_P'],out[nm+'_N'],out[nm+'_U'],out[nm+'_W']=Q,NQ,U,B
        for k,p in enumerate(m['primitives']): out[f'{nm}_t{k}']=g.acc(p['indices']).reshape(-1,3).astype(int)
        if nm=='muka':
            nt=[t.split('Fcl_')[-1] for t in m['primitives'][0]['extras']['targetNames']]
            for kn,ds in MORF.items():
                D=sum(g.acc(m['primitives'][0]['targets'][nt.index(d)]['POSITION']).astype(float) for d in ds); out['morf_'+kn]=ubah(np.einsum('nk,nkij,nj->ni',W,M[J],np.c_[D,np.zeros(len(D))])[:,:3]*100)
    return g,out
if __name__=='__main__':
    g,o=ambil(os.environ['VRM']); np.savez_compressed('naya_dasar.npz',**o); os.makedirs(os.environ.get('GBR','/home/claude/kerja/anime/tex'),exist_ok=True)
    for i,im in enumerate(g.j['images']): g.gambar(i).save(os.path.join(os.environ.get('GBR','/home/claude/kerja/anime/tex'),im['name']+'.png'))
    for k in ('badan','muka'):
        for q in range(12):
            if f'{k}_t{q}' in o: t=o[f'{k}_t{q}']; P=o[k+'_P'][np.unique(t)]; print(k,q,len(t),len(P),P.min(0).round(1),P.max(0).round(1))
    print({t:o['K'][IDX[t]].round(1).tolist() for t in ('Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','L Finger1','L Finger0','L Thigh','L Calf','L Foot','L Toe0')})
