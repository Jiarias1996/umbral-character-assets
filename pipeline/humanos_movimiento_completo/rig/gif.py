import sys,json;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
a=json.loads(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=a['blend'])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
ob.animation_data.action=bpy.data.actions[a['act']];n=int(ob.animation_data.action.frame_range[1])
bpy.context.scene.cycles.samples=10
for f in range(0,n,a.get('step',2)):
    bpy.context.scene.frame_set(f);shoot(tuple(a['c']),a['size'],a['ang'],f"{a['out']}_{f:03d}.png",elev_deg=a.get('elev',5),res=a.get('res',320))
