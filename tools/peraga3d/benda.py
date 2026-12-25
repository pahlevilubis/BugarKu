"""Benda pendukung (matras, kursi, dinding, botol) -> web/benda.bin. Butuh modul bpy."""
import bpy, bmesh, numpy as np, struct
def mulai(): bpy.ops.wm.read_factory_settings(use_empty=True)
BAG=[]
def tambah(bm, warna, halus=False):
    BAG.append((bm,warna,halus))
def kotak(dim, loc, bevel, warna, seg=3, rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts: v.co.x*=dim[0]; v.co.y*=dim[1]; v.co.z*=dim[2]
    if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=seg,profile=0.5,affect='EDGES')
    if rot is not None:
        import mathutils; bmesh.ops.rotate(bm,verts=bm.verts,cent=(0,0,0),matrix=mathutils.Matrix.Rotation(rot[1],3,rot[0]))
    for v in bm.verts: v.co.x+=loc[0]; v.co.y+=loc[1]; v.co.z+=loc[2]
    tambah(bm,warna)
def papan(dim, r, loc, warna, bevel=0.25):
    """papan datar sudut membulat"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts: v.co.x*=dim[0]; v.co.y*=dim[1]; v.co.z*=dim[2]
    teg=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>1e-4]
    if r: bmesh.ops.bevel(bm,geom=teg,offset=r,segments=6,profile=0.5,affect='EDGES')
    if bevel:
        ats=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5 and len(e.link_faces)==2 and abs(e.calc_face_angle(0))>0.5]
        bmesh.ops.bevel(bm,geom=ats,offset=bevel,segments=2,profile=0.5,affect='EDGES')
    for v in bm.verts: v.co.x+=loc[0]; v.co.y+=loc[1]; v.co.z+=loc[2]
    tambah(bm,warna)
def putar(profil, warna, n=28, loc=(0,0,0), sumbu='Z'):
    """benda putar dari profil [(r,z)..]"""
    bm=bmesh.new(); cin=[]
    for r,z in profil:
        ring=[]
        for i in range(n):
            a=2*np.pi*i/n; ring.append(bm.verts.new((r*np.cos(a),r*np.sin(a),z)))
        cin.append(ring)
    for a,b in zip(cin,cin[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(cin[0][::-1]); bm.faces.new(cin[-1])
    for v in bm.verts:
        x,y,z=v.co
        if sumbu=='Y': v.co=(x,z,y)
        v.co.x+=loc[0]; v.co.y+=loc[1]; v.co.z+=loc[2]
    if sumbu=='Y': bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    tambah(bm,warna,True)
def ambil():
    pos=[];nor=[];war=[];idx=[]; 
    for bm,w,hl in BAG:
        bm.normal_update(); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.normal_update()
        w=list(w)+[255]*(4-len(w))
        for f in bm.faces:
            i0=len(pos)
            for l in f.loops:
                # normal halus bila sudut antar bidang kecil
                n=np.zeros(3)
                for g in l.vert.link_faces:
                    if g.normal.dot(f.normal)>(0.55 if not hl else 0.3): n+=np.array(g.normal)*g.calc_area()
                n/=max(np.linalg.norm(n),1e-9); pos.append(l.vert.co[:]); nor.append(n); war.append(w)
            idx+= [i0,i0+1,i0+2]
        bm.free()
    BAG.clear(); pos=np.array(pos,'f4'); nor=np.array(nor); war=np.array(war)
    k=np.c_[np.round(pos*50).astype(int),np.round(nor*60).astype(int),war]
    u,fi,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); return pos[fi],nor[fi],war[fi],inv.ravel()[np.array(idx)]
def tulis(daftar, keluar):
    with open(keluar,'wb') as f:
        f.write(b'BPB1'+struct.pack('<I',len(daftar)))
        for p,n,w,i in daftar:
            v=np.zeros(len(p),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4)]); v['p']=p; v['n'][:,:3]=np.clip(np.round(n*127),-127,127); v['c']=w
            f.write(struct.pack('<II',len(p),len(i))+v.tobytes()+i.astype('<u2').tobytes()); f.write(b'\0'*((4-(len(i)*2)%4)%4)); print(len(p),'titik',len(i)//3,'segitiga')
if __name__=='__main__':
    mulai(); D=[]
    # 0 matras (permukaan atas z=0.8)
    papan((186,64,0.8),5,(0,0,0.4),(66,76,98),0.2)
    for sx in (-1,1): papan((1.6,54,0.02),0.6,(sx*84,0,0.811),(255,138,92),0)
    D.append(ambil())
    # 1 kursi: dudukan depan di x=+21, tinggi 45, sandaran di x=-21
    kotak((44,44,4),(0,0,43),1.3,(196,150,108))
    kotak((3,42,20),(-21.5,0,76),1.2,(196,150,108),rot=('Y',-0.06))
    for sx in (-1,1):
        for sy in (-1,1): kotak((3.2,3.2,41.5),(sx*18.6,sy*18.6,20.8),0.7,(58,64,78))
    for sy in (-1,1): kotak((2.6,2.6,46),(-21.2,sy*17.5,64),0.7,(58,64,78),rot=('Y',-0.06))
    for sy in (-1,1): kotak((34,2,2),(0,sy*18.6,14),0.5,(58,64,78))
    D.append(ambil())
    # 2 dinding: permukaan di x=0 menghadap -X
    kotak((6,190,214),(3,0,107),0.8,(226,230,236)); kotak((1.2,190,9),(-0.6,0,4.5),0.3,(206,211,220)); D.append(ambil())
    # 3 botol: sumbu Y, pusat genggaman di 0
    putar([(2.2,-11.2),(3.3,-10.6),(3.5,-9.4),(3.5,-3.4),(3.0,-2.2),(3.0,2.2),(3.5,3.4),(3.5,6.4),(3.0,8.6),(1.5,10.6),(1.45,11.4)],(150,205,240,225),24,sumbu='Y')
    putar([(1.75,11.2),(1.85,11.3),(1.85,13.0),(1.6,13.3)],(255,106,61,255),20,sumbu='Y'); D.append(ambil())
    # 4 bangku kokoh tanpa sandaran (permukaan z=45), panjang di sumbu Y
    papan((38,92,5),3,(0,0,42.5),(196,150,108),0.6)
    for sx in (-1,1):
        for sy in (-1,1): kotak((4,4,40.5),(sx*14.5,sy*39,20.2),0.8,(58,64,78))
    for sy in (-1,1): kotak((27,2.4,2.4),(0,sy*39,12),0.5,(58,64,78))
    kotak((2.4,78,3.2),(0,0,37.5),0.5,(58,64,78)); D.append(ambil())
    tulis(D,'web/benda.bin')
