import bpy,numpy as np,json,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
B=ob.data.bones;n=[b.name for b in B];par=[n.index(b.parent.name) if b.parent else -1 for b in B]
v=np.empty(len(m.data.vertices)*3);m.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);g=[x.name for x in m.vertex_groups];W=np.zeros((len(v),len(n)),np.float32)
for q in m.data.vertices:
    for e in q.groups:
        if g[e.group] in n: W[q.index,n.index(g[e.group])]=e.weight
t=np.array([[t.vertices[0],t.vertices[1],t.vertices[2]] for t in (m.data.calc_loop_triangles() or m.data.loop_triangles)])
np.savez(sys.argv[-1],names=n,par=par,head=[b.head_local[:] for b in B],tail=[b.tail_local[:] for b in B],R=[np.array(b.matrix_local.to_3x3()) for b in B],v=v,W=W,tri=t)
