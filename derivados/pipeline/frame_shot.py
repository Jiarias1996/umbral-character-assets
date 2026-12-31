import sys,json;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
a=json.loads(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=a['blend'])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
for s in a['shots']:
    ob.animation_data.action=bpy.data.actions[s['act']];bpy.context.scene.frame_set(s['f'])
    shoot(tuple(s['c']),s['size'],s['ang'],s['out'],elev_deg=s.get('elev',0),res=s.get('res',500))
