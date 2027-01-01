"""one .blend/.glb with several clips. args: src.blend out name=npz ..."""
import bpy,sys,subprocess,os
TMP=f'/home/claude/work/_d{os.getpid()}.blend'
i=sys.argv.index('--');src,out,*cl=sys.argv[i+1:];cur=src;names=[]
for c in cl:
    n,z=c.split('=');subprocess.run([sys.executable,'-I','/home/claude/scripts/bake.py',cur,z,n,'2',TMP],check=True,stdout=subprocess.DEVNULL);cur=TMP;names.append(n)
bpy.ops.wm.open_mainfile(filepath=cur)
for a in list(bpy.data.actions):
    if a.name not in names: bpy.data.actions.remove(a)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for n in [x for x in names if x.split('_',2)[-1] not in('Idle','Fire','Reload','Pump','Load') and not x.endswith(('Raise','Lower'))]:
    ip=bpy.data.actions[n].copy();ip.name=n+'_InPlace';ip.use_fake_user=True
    for f in ip.layers[0].strips[0].channelbags[0].fcurves:
        if f.data_path.startswith('pose.bones["Root"]'):   # neither path nor heading: the game moves and turns the character
            k=len(f.keyframe_points);v=[0.0]*(2*k);f.keyframe_points.foreach_get('co',v);v[1::2]=[v[1]]*k;f.keyframe_points.foreach_set('co',v);f.update()
ob.animation_data.action=bpy.data.actions[names[0]];bpy.context.scene.frame_start=0
for _ in range(10): bpy.data.orphans_purge()
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True);bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',use_selection=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_image_format='AUTO',export_yup=True,export_apply=False,export_tangents=True)
print('EXPORTED',[a.name for a in bpy.data.actions])
