import bpy,bmesh,sys
src=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
bm=bmesh.new();bm.from_mesh(o.data)
print("verts",len(bm.verts),"faces",len(bm.faces))
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
nm=sum(1 for e in bm.edges if not e.is_manifold);bd=sum(1 for e in bm.edges if e.is_boundary)
seen=set();sizes=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f];seen.add(f.index);n=0
    while st:
        g=st.pop();n+=1
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index);st.append(h)
    sizes.append(n)
sizes.sort(reverse=True)
print("RESULT",src.split('/')[-2:],"welded_verts",len(bm.verts),"nonmanifold_edges",nm,"boundary_edges",bd,"islands",len(sizes),"top",sizes[:6],"small(<50)",sum(1 for s in sizes if s<50))
