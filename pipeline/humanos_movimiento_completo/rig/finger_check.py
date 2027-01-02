import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import POSES
FING=['Thumb','Index','Middle','Ring','Little']
def finger_of(n):
    for s in ('Left','Right'):
        for f in FING:
            if n.startswith(s+f): return s+f
    return None
def run(blend,poses=('Rest','ArmsDown','Reach_Grip'),acts=('Idle','Walk','Hands_Relaxed','Hands_Grip','Hands_Fist'),step=3):
    from hand_tune import Checker
    bpy.ops.wm.open_mainfile(filepath=blend)
    ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
    if ob.animation_data:
        ob.animation_data.action=None
        for tr in ob.animation_data.nla_tracks: tr.mute=True
    from posing import clear;clear(ob)
    C=Checker(ob,m);rep={'fingers':len(C.segs),'rest_baseline_verts':int(sum((v>0.001).sum() for v in C.base.values())),'results':{}}
    def same_hand_only(pr): return {k:v for k,v in pr.items() if k.split('/')[0][:4]==k.split('/')[1][:4]}
    for p in poses:
        POSES[p](ob);b,d,pr=C.measure()
        rep['results']['pose:'+p]=dict(new_verts_inside_other_finger=b,max_new_depth_mm=round(d*1000,1),pairs=dict(sorted(pr.items(),key=lambda x:-x[1])[:4]))
    clear(ob)
    for an in acts:
        act=bpy.data.actions.get(an)
        if not act: continue
        ob.animation_data.action=act;worst=(0,0,None,{})
        for f in range(int(act.frame_range[0]),int(act.frame_range[1])+1,step):
            bpy.context.scene.frame_set(f);b,d,pr=C.measure()
            if b>worst[0] or (b==worst[0] and d>worst[1]): worst=(b,d,f,pr)
        rep['results']['anim:'+an]=dict(worst_frame=worst[2],new_verts_inside_other_finger=worst[0],max_new_depth_mm=round(worst[1]*1000,1),pairs=dict(sorted(worst[3].items(),key=lambda x:-x[1])[:4]))
        ob.animation_data.action=None
    return rep
if __name__=='__main__':
    A=os.environ.get('ACTS');acts=tuple(a.name for a in bpy.data.actions) if False else None
    if A=='ALL':
        bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]);acts=tuple(a.name for a in bpy.data.actions)
    r=run(sys.argv[-1],acts=acts) if acts else run(sys.argv[-1]);print("FINGERREP",json.dumps(r))
