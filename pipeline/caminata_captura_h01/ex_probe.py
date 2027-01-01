import bpy,sys,numpy as np
import scipy.sparse as s,scipy.sparse.csgraph as g
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in bpy.data.objects: print(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '', [m.name for m in o.data.materials] if o.type=='MESH' else '',o.matrix_world.to_translation()[:] if o.type=='MESH' else '',[x.name for x in o.modifiers])
me=[o for o in bpy.data.objects if o.type=='MESH'][0];m=me.data
V=np.array([v.co for v in m.vertices]);print('bbox',V.min(0),V.max(0),'tris',len(m.polygons),'shapekeys',m.shape_keys)
e=np.array([x.vertices[:] for x in m.edges]);n,l=g.connected_components(s.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))))
h=V[:,2]>1.42
c=np.bincount(l)
for i in np.argsort(-c):
    k=l==i
    if V[k][:,2].max()>1.42 and (c[i]>12): print('comp',i,c[i],V[k].min(0).round(3),V[k].max(0).round(3))
print('small head comps',sum(1 for i in range(n) if c[i]<=12 and V[l==i][:,2].max()>1.42))
for im in bpy.data.images: print(im.name,im.size[:],im.filepath,bool(im.packed_file))
mt=m.materials[0]
for x in mt.node_tree.nodes: print(x.type,x.name,getattr(x,'image',None))
print([b.name for b in [o for o in bpy.data.objects if o.type=='ARMATURE'][0].data.bones][:12])
hb=[o for o in bpy.data.objects if o.type=='ARMATURE'][0].data.bones['Head'];print('head',hb.matrix_local,hb.tail_local,[c.name for c in hb.children])
