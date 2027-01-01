import bpy,sys,numpy as np,bmesh
import scipy.sparse as s,scipy.sparse.csgraph as g
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/FC/base_2k_cara.blend')
me=[o for o in bpy.data.objects if o.type=='MESH'][0];m=me.data
print('custom normals',m.has_custom_normals,'uv',[u.name for u in m.uv_layers],'attrs',[a.name for a in m.attributes][:20],'smooth',sum(p.use_smooth for p in m.polygons))
V=np.array([v.co for v in m.vertices]);e=np.array([x.vertices[:] for x in m.edges]);n,l=g.connected_components(s.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))))
k=np.where(np.bincount(l)==2985)[0][0];bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
be=[x for x in bm.edges if x.is_boundary and l[x.verts[0].index]==k];print('boundary edges skin',len(be));
for x in be:
    c=(x.verts[0].co+x.verts[1].co)/2
    if c.y<0.02 : print('  ',tuple(round(t,4) for t in c))
print('nonmanifold',len([x for x in bm.edges if len(x.link_faces)>2 and l[x.verts[0].index]==k]))
F=np.array([p.vertices[:] for p in m.polygons]);sk=l[F[:,0]]==k
uv=np.zeros(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);ls=np.array([p.loop_start for p in m.polygons]);FU=uv[ls[:,None]+np.arange(3)]
N=np.zeros(len(m.loops)*3);m.corner_normals.foreach_get('vector',N);FN=N.reshape(-1,3)[ls[:,None]+np.arange(3)]
np.savez('/home/claude/work/EX/skin.npz',V=V,F=F[sk],FU=FU[sk],FN=FN[sk],fi=np.where(sk)[0])
import io
from PIL import Image
for i in range(3):
    im=bpy.data.images[f'Image_{i}'];a=np.array(im.pixels[:],np.float32).reshape(2048,2048,-1);np.save(f'/home/claude/work/EX/im{i}.npy',a);print(i,a.shape,im.colorspace_settings.name)
