import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import clear
from hand_tune import apply_hand
blend,out=sys.argv[-2],sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
tune=json.loads(ob.get('hand_tune','{}'));am=json.loads(ob.get('hand_amts','{"relaxed":16,"grip":45,"fist":56}'))
bpy.context.scene.cycles.samples=12
for side,sg in (('Left',1),('Right',-1)):
    hb=ob.data.bones[side+'Hand'];c=(np.array(hb.head_local)*0.4+np.array(hb.tail_local)*0.6)
    for k in ('relaxed','grip','fist'):
        clear(ob);apply_hand(ob,side,am[k],tune);bpy.context.view_layer.update()
        shoot(tuple(c),0.24,0,f"{out}_{side}_{k}.png",elev_deg=-30,res=200)
