"""dump of the mesh of NN: work/H/NN/fx/raw.npz (V,F,uv,normals,components,weights) + im0..2.npy"""
import bpy,sys,os,numpy as np,json
import scipy.sparse as s,scipy.sparse.csgraph as g
n=sys.argv[-1];W=f'/home/claude/work/H/{n}/';os.makedirs(W+'fx',exist_ok=True);bpy.ops.wm.open_mainfile(filepath=W+'base_2k.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];m=me.data
assert all(len(p.vertices)==3 for p in m.polygons)
V=np.array([v.co for v in m.vertices]);F=np.array([p.vertices[:] for p in m.polygons]);e=np.array([x.vertices[:] for x in m.edges]);k,l=g.connected_components(s.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))))
uv=np.zeros(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);N=np.zeros(len(m.loops)*3);m.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);ls=np.array([p.loop_start for p in m.polygons]);ix=ls[:,None]+np.arange(3)
gn=[x.name for x in me.vertex_groups];WT=np.zeros((len(V),len(gn)),np.float32)
for q in m.vertices:
    for a in q.groups: WT[q.index,a.group]=a.weight
np.savez(W+'fx/raw.npz',V=V,F=F,FU=uv[ix],FN=N[ix],l=l,W=WT,wn=gn)
names=[]
for nd in m.materials[0].node_tree.nodes:
    if nd.type=='TEX_IMAGE': names.append((nd.name,nd.image.name,nd.image.size[:],nd.image.colorspace_settings.name,[x.to_node.name+'/'+x.to_socket.name for o in nd.outputs for x in o.links]))
for i in range(3): im=bpy.data.images[f'Image_{i}'] if f'Image_{i}' in bpy.data.images else bpy.data.images[i];a=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(a);np.save(W+f'fx/im{i}.npy',a.reshape(im.size[1],im.size[0],4)[...,:3].astype(np.float16))
c=np.bincount(l);o=[]
for i in np.argsort(-c):
    v=V[l==i]
    if v[:,2].max()>1.42 and c[i]>=30: o.append((int(i),int(c[i]),v.min(0).round(3).tolist(),v.max(0).round(3).tolist()))
print('####',n,len(V),me.name,len(names),names);print('huesos',gn[:3],'custom',m.has_custom_normals);[print('  ',q) for q in o[:14]];print('  chicos',sum(1 for i in range(k) if c[i]<30 and V[l==i][:,2].max()>1.42))
