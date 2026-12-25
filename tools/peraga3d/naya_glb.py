import json,struct,numpy as np,io
from PIL import Image
KOMP={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; JML={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read(); n=struct.unpack_from('<I',b,12)[0]; s.j=json.loads(b[20:20+n]); s.b=b[20+n+8:]
        N=s.j['nodes']; s.induk=[-1]*len(N)
        for i,q in enumerate(N):
            for c in q.get('children',[]): s.induk[c]=i
        s.dunia=[None]*len(N)
        for i in range(len(N)): s._w(i)
        s.nama=[q.get('name','') for q in N]
    def _w(s,i):
        if s.dunia[i] is not None: return s.dunia[i]
        q=s.j['nodes'][i]; M=np.eye(4)
        if 'matrix' in q: M=np.array(q['matrix'],float).reshape(4,4).T
        else:
            x,y,z,w=q.get('rotation',[0,0,0,1]); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
            M[:3,:3]=R*np.array(q.get('scale',[1,1,1])); M[:3,3]=q.get('translation',[0,0,0])
        s.dunia[i]=M if s.induk[i]<0 else s._w(s.induk[i])@M; return s.dunia[i]
    def acc(s,i):
        a=s.j['accessors'][i]; n=JML[a['type']]; dt=np.dtype(KOMP[a['componentType']])
        if 'bufferView' not in a: r=np.zeros((a['count'],n),dt)
        else:
            v=s.j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or dt.itemsize*n
            r=np.ndarray((a['count'],n),dt,s.b,o,(st,dt.itemsize)).copy()
        if 'sparse' in a:
            sp=a['sparse']; vi,vv=s.j['bufferViews'][sp['indices']['bufferView']],s.j['bufferViews'][sp['values']['bufferView']]
            ii=np.frombuffer(s.b,KOMP[sp['indices']['componentType']],sp['count'],vi.get('byteOffset',0)+sp['indices'].get('byteOffset',0)); r[ii]=np.frombuffer(s.b,dt,sp['count']*n,vv.get('byteOffset',0)+sp['values'].get('byteOffset',0)).reshape(-1,n)
        return r
    def gambar(s,i):
        v=s.j['bufferViews'][s.j['images'][i]['bufferView']]; o=v.get('byteOffset',0); return Image.open(io.BytesIO(s.b[o:o+v['byteLength']]))
