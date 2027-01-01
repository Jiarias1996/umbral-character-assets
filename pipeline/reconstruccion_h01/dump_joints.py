"""Blender playback of baked clips: world head position of every deforming bone per frame, plus a check of anything
that could add motion on top of the clip (constraints, drivers, NLA layers, shape keys, extra modifiers).
args: anim.blend out.json Act1,Act2"""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,out,acts=sys.argv[-3:];acts=acts.split(',')
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
ad=ob.animation_data
layers={'constraints':sum(len(pb.constraints) for pb in ob.pose.bones),'drivers':len(ad.drivers) if ad else 0,
        'nla_tracks':len(ad.nla_tracks),'nla_tracks_unmuted':sum(1 for t in ad.nla_tracks if not t.mute),
        'mesh_shape_keys':0 if me.data.shape_keys is None else len(me.data.shape_keys.key_blocks),
        'mesh_modifiers':[m.type for m in me.modifiers],'object_constraints':len(ob.constraints)+len(me.constraints)}
for t in ad.nla_tracks: t.mute=True
A={a.name:a for a in bpy.data.actions};R={'layers':layers,'clips':{}}
for an in acts:
    ad.action=A[an];f0,f1=[int(x) for x in A[an].frame_range];fr=[]
    for f in range(f0,f1+1):
        sc.frame_set(f);fr.append({pb.name:list(ob.matrix_world@pb.head) for pb in ob.pose.bones if pb.bone.use_deform})
    R['clips'][an]=fr
json.dump(R,open(out,'w'));print('DUMP_OK',json.dumps(layers))
