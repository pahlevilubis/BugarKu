"""
Ambil data mesh + tulang dari model Rocketbox (FBX) memakai modul Blender, simpan sebagai .npz.
Ruang koordinat: +X depan, +Y kiri badan, +Z atas, satuan cm, panggul di (0,0,0) saat pose bawaan.
"""
import bpy, sys, numpy as np

import os
SRC = os.environ.get('ROCKETBOX', 'rocketbox')   # folder berisi f/ dan m/ (lihat README.md)

def ambil(d, keluar):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f'{SRC}/{d}/model.fbx')
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    ob = next(o for o in bpy.data.objects if o.type == 'MESH')
    arm.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    me = ob.data
    M = np.array(arm.matrix_world.inverted() @ ob.matrix_world)
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    co = co @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl = np.empty(nt * 3, int); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3)
    tm = np.empty(nt, int); me.loop_triangles.foreach_get('material_index', tm)
    nl = len(me.loops)
    lv = np.empty(nl, int); me.loops.foreach_get('vertex_index', lv)
    uv = np.empty(nl * 2); me.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2)
    no = np.empty(nl * 3); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    R = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3])))
    no = no @ R.T
    no /= np.linalg.norm(no, axis=1, keepdims=True)
    names = [b.name.replace('Bip01 ', '') for b in arm.data.bones]
    par = [names.index(b.parent.name.replace('Bip01 ', '')) if b.parent else -1 for b in arm.data.bones]
    head = np.array([b.head_local[:] for b in arm.data.bones])
    gi = {g.index: names.index(g.name.replace('Bip01 ', '')) for g in ob.vertex_groups if g.name.replace('Bip01 ', '') in names}
    W = np.zeros((n, len(names)))
    for v in me.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index, gi[g.group]] += g.weight
    s = W.sum(1)
    print(d, 'verts', n, 'tris', nt, 'materials', [m.name for m in me.materials], 'weight sum', s.min(), s.max(), 'influences max', (W > 1e-4).sum(1).max())
    print(' bounds', co.min(0).round(2), co.max(0).round(2))
    np.savez_compressed(keluar, co=co, tl=tl, tm=tm, lv=lv, uv=uv, no=no, names=np.array(names), par=np.array(par), head=head, W=W,
                        mats=np.array([m.name for m in me.materials]))

ambil('f', 'f_mentah.npz')
ambil('m', 'm_mentah.npz')
