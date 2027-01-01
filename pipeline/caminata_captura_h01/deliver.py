import bpy,sys,subprocess
src,npz,out=sys.argv[-3:]
P=[sys.executable,'-I','/home/claude/scripts/bake.py']
subprocess.run(P+[src,npz,'Walk','2','/home/claude/work/_d.blend'],check=True,stdout=subprocess.DEVNULL)
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/_d.blend')
for a in list(bpy.data.actions):
    if a.name!='Walk': bpy.data.actions.remove(a)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];w=bpy.data.actions['Walk'];ip=w.copy();ip.name='Walk_InPlace';ip.use_fake_user=True
for f in ip.layers[0].strips[0].channelbags[0].fcurves:
    if f.data_path=='pose.bones["Root"].location':
        n=len(f.keyframe_points);v=[0.0]*(2*n);f.keyframe_points.foreach_get('co',v);v[1::2]=[v[1]]*n;f.keyframe_points.foreach_set('co',v);f.update()
# Hips is keyed relative to Root, so removing the root travel leaves the body motion untouched
ob.animation_data.action=w;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=130
for i in range(10): bpy.data.orphans_purge()
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',use_selection=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_image_format='AUTO',export_yup=True,export_apply=False,export_tangents=True)
print('EXPORTED')
