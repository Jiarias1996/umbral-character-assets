"""test body for the face of one human: base_2k_cara.blend with one short clip (head turning), exported like deliver5.py.  hf_prueba.py NN out_without_extension"""
import bpy,sys,math
n,out=sys.argv[1:3];bpy.ops.wm.open_mainfile(filepath=f'/home/claude/work/H/{n}/base_2k_cara.blend');sc=bpy.context.scene;sc.render.fps=60
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
ob.animation_data_clear();ob.animation_data_create();ob.animation_data.action=bpy.data.actions.new('Prueba_Giro');pb=ob.pose.bones['Head'];pb.rotation_mode='QUATERNION'
for f,a in((1,0),(15,20),(30,0)): pb.rotation_quaternion=(math.cos(math.radians(a/2)),0,math.sin(math.radians(a/2)),0);pb.keyframe_insert('rotation_quaternion',frame=f)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend',compress=True);bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in('ARMATURE','MESH'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out+'.glb',export_format='GLB',use_selection=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_image_format='AUTO',export_yup=True,export_apply=False,export_tangents=True);print('EXPORTED')
