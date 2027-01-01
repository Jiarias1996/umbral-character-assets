import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in list(ob.animation_data.nla_tracks): tr.mute=False
ob.animation_data.action=None
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH') and not o.name.startswith('Sphere') and not o.name.startswith('Cylinder'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=sys.argv[-1],export_format='GLB',use_selection=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_image_format='AUTO',export_yup=True,export_apply=False,export_tangents=True)
print("EXPORTED")
