import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
arms=[o for o in bpy.data.objects if o.type=='ARMATURE'];meshes=[o for o in bpy.data.objects if o.type=='MESH']
print("RT",[(o.name,o.type,[m.type for m in o.modifiers],len(o.vertex_groups) if o.type=="MESH" else 0, o.parent.name if o.parent else None) for o in bpy.data.objects])
