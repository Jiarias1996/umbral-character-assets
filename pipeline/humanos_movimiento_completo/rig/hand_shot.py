import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import clear
from hand_tune import apply_hand
blend,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if ob.animation_data:
    ob.animation_data.action=None
    for tr in ob.animation_data.nla_tracks: tr.mute=True
tune=json.loads(ob.get('hand_tune','{}'))
for side,sg in (('Left',1),('Right',-1)):
    hb=ob.data.bones[side+'Hand'];c=(np.array(hb.head_local)+np.array(hb.tail_local))/2
    for amt in (16,45,80):
        clear(ob);apply_hand(ob,side,amt,tune);bpy.context.view_layer.update()
        for ang,el,tag in ((0,-60,'below'),(sg*90,10,'side'),(0,25,'front')):
            shoot(tuple(c),0.24,ang,f"{out}_{side}_{amt}_{tag}.png",elev_deg=el,res=260)
