"""Anatomical arm angles per frame, measured in the chest frame, for chosen actions.
args: anim.blend out.json Act1,Act2,...
Per frame and side: shoulder flexion (+forward) and abduction (+out) of the upper arm, elbow flexion (0 = straight),
forearm pitch vs world horizontal, elbow-out angle (0 = elbow points back, 90 = points sideways),
elbow and wrist distance from the body midline (chest frame, m)."""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,out,acts=sys.argv[-3:];acts=acts.split(',')
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
A={a.name:a for a in bpy.data.actions};P=ob.pose.bones
def chest_frame():
    M=ob.matrix_world@P['Chest'].matrix;R0=P['Chest'].bone.matrix_local.to_3x3()
    Rc=M.to_3x3()@R0.inverted()   # world rotation of chest relative to its rest (rest = world axes)
    return np.array(Rc.normalized()),np.array(M.translation)
res={}
for an in acts:
    if an not in A: continue
    ob.animation_data.action=A[an];f0,f1=[int(x) for x in A[an].frame_range];rows=[]
    for f in range(f0,f1+1):
        sc.frame_set(f);Rc,c=chest_frame();row={'f':f}
        for s,sg in (('Left',1),('Right',-1)):
            sh=np.array(ob.matrix_world@P[s+'UpperArm'].head);el=np.array(ob.matrix_world@P[s+'LowerArm'].head);wr=np.array(ob.matrix_world@P[s+'Hand'].head)
            u=Rc.T@(el-sh);u/=np.linalg.norm(u);fa=Rc.T@(wr-el);fa/=np.linalg.norm(fa)
            flex=math.degrees(math.atan2(-u[1],-u[2]))          # forward (-Y) positive, hanging = 0
            abd=math.degrees(math.atan2(sg*u[0],math.hypot(u[1],u[2])))
            elb=math.degrees(math.acos(max(-1,min(1,float(np.dot(u,fa))))))
            fw=(wr-el)/np.linalg.norm(wr-el);pitch=math.degrees(math.asin(fw[2]))
            # where does the elbow point: component of elbow off the shoulder-wrist line, in chest frame, horizontal part
            sw=Rc.T@(wr-sh);e=Rc.T@(el-sh);perp=e-sw*np.dot(e,sw)/max(1e-9,np.dot(sw,sw))
            out_deg=math.degrees(math.atan2(sg*perp[0],perp[1])) if np.linalg.norm(perp)>0.01 else None   # 0=back(+Y),90=out
            el_c=Rc.T@(el-c);wr_c=Rc.T@(wr-c)
            row[s]={'flex':round(flex,1),'abd':round(abd,1),'elbow':round(elb,1),'forearm_pitch':round(pitch,1),'elbow_out':None if out_deg is None else round(out_deg,1),
                    'elbow_x':round(float(sg*el_c[0]),3),'wrist_x':round(float(sg*wr_c[0]),3),'wrist_fwd':round(float(-wr_c[1]),3),'wrist_z':round(float(wr_c[2]),3)}
        rows.append(row)
    def rng(k,s): v=[r[s][k] for r in rows if r[s][k] is not None];return [round(min(v),1),round(max(v),1)] if v else None
    res[an]={'frames':rows,'summary':{s:{k:rng(k,s) for k in ('flex','abd','elbow','forearm_pitch','elbow_out','elbow_x','wrist_x','wrist_fwd','wrist_z')} for s in ('Left','Right')}}
json.dump(res,open(out,'w'),indent=0)
for an,v in res.items(): print('ARMK',an,json.dumps(v['summary']))
