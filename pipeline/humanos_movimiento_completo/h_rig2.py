"""weights of base_2k_cara.blend into rig.npz (same bones and order)   h_rig2.py NN"""
import bpy,sys,numpy as np
n=sys.argv[-1];W_=f'/home/claude/work/H/{n}/';bpy.ops.wm.open_mainfile(filepath=W_+'base_2k_cara.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];r=dict(np.load(W_+'rig.npz'));N=[str(x) for x in r['names']]
v=np.empty(len(m.data.vertices)*3);m.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);print(n,'malla igual',len(v)==len(r['v']) and np.abs(v-r['v']).max()<1e-6,'huesos',max(np.abs(np.array(ob.data.bones[b].head_local)-r['head'][i]).max() for i,b in enumerate(N)))
g=[x.name for x in m.vertex_groups];W=np.zeros((len(v),len(N)),np.float32)
for q in m.data.vertices:
    for e in q.groups:
        if g[e.group] in N: W[q.index,N.index(g[e.group])]=e.weight
m.data.calc_loop_triangles();r['v']=v;r['W']=W;r['tri']=np.array([t.vertices[:] for t in m.data.loop_triangles]);np.savez(W_+'rig.npz',**r)
h=lambda b:r['head'][N.index(b)].round(3);print('   caderas',h('LeftUpperLeg'),'rodilla',h('LeftLowerLeg'),'tobillo',h('LeftFoot'),'cintura',h('Spine'),'cuello',h('Neck'),'cabeza',h('Head'),'hombro',h('LeftUpperArm'),'peso',W.sum(1).min())
