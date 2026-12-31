import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,lmfile=sys.argv[-2],sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=blend);LM=json.load(open(lmfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
rep={}
for act in bpy.data.actions:
    ob.animation_data.action=act;prev={};sl=[];minz=9
    legs=[j['name'] for j in LM.get('legs',[])]
    for f in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
        sc.frame_set(f)
        for n in legs:
            p=ob.pose.bones[n+'Foot'].head.copy();rz=ob.data.bones[n+'Foot'].head_local.z
            c=p.z<rz+0.005;minz=min(minz,p.z-rz)
            if c and n in prev and prev[n][1]: sl.append((Vector((p.x,p.y))-Vector((prev[n][0].x,prev[n][0].y))).length)
            prev[n]=(p,c)
    rep[act.name]=dict(max_slide_mm=round(1000*max(sl+[0]),1),contacts=len(sl),min_ankle_below_rest_mm=round(1000*min(minz,0),1))
print("LEGREP",json.dumps(rep))
