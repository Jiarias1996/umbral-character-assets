import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import POSES
blend,out=sys.argv[-2],sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
sc=bpy.context.scene;sc.cycles.samples=10
ob.animation_data.action=bpy.data.actions['Idle'];sc.frame_set(0);shoot((0,0,0.85),1.95,0,out+'_a.png',elev_deg=5,res=260)
ob.animation_data.action=bpy.data.actions['Walk_InPlace'];sc.frame_set(8);shoot((0,0,0.85),1.95,90,out+'_b.png',elev_deg=5,res=260)
sc.frame_set(24);shoot((0,0,0.85),1.95,40,out+'_c.png',elev_deg=8,res=260)
ob.animation_data.action=None;POSES['Squat'](ob);bpy.context.view_layer.update();shoot((0,-0.1,0.6),1.5,35,out+'_d.png',elev_deg=10,res=260)
