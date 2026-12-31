"""Deformation stress tests on the human rig: wrist twist (candy wrapper), elbow and knee bend volume, shoulder raise."""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import clear,rot_world
from helpers_drive import drive_helpers
blend,out=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
if ob.animation_data:
    ob.animation_data.action=None
    for t in ob.animation_data.nla_tracks: t.mute=True
P=ob.pose.bones
def coords():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();em=m.evaluated_get(dg);mm=em.to_mesh();a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear();return a.reshape(-1,3)
rest=verts_np(m)
def ring(points,center,axis,rad=0.03,band=0.02):
    a=np.array(axis)/np.linalg.norm(axis);d=points-np.array(center);t=d@a;sel=np.abs(t)<band
    rr=np.linalg.norm(d[sel]-np.outer(t[sel],a),axis=1);return sel,rr
def test(joint,child,setup,band=0.025):
    clear(ob);bpy.context.view_layer.update()
    J=np.array(P[joint].head);C=np.array(P[child].head) if child else np.array(P[joint].tail);ax=C-J
    sel,r0=ring(rest,J,ax,band=band)
    setup();drive_helpers(ob);Pv=coords()
    Jn=np.array(P[joint].head);
    # use per-vertex distance to the posed joint center for the same vertex set (volume proxy)
    d0=np.linalg.norm(rest[sel]-J,axis=1);d1=np.linalg.norm(Pv[sel]-Jn,axis=1)
    return dict(verts=int(sel.sum()),mean_radius_ratio=round(float(d1.mean()/d0.mean()),3),min_ratio_p5=round(float(np.percentile(d1/d0,5)),3))
res={}
res['wrist_twist_90']=test('RightHand',None,lambda:rot_world(ob,'RightHand',tuple(np.array(P['RightHand'].tail-P['RightHand'].head)/P['RightHand'].length),90))
res['wrist_twist_90_forearm_mid']=test('RightLowerArm','RightHand',lambda:rot_world(ob,'RightHand',tuple(np.array(P['RightHand'].tail-P['RightHand'].head)/P['RightHand'].length),90),band=0.05)
res['elbow_bend_130']=test('RightLowerArm',None,lambda:rot_world(ob,'RightLowerArm','Z',-130))
res['knee_bend_120']=test('RightLowerLeg',None,lambda:rot_world(ob,'RightLowerLeg','X',-120))
res['shoulder_raise_70']=test('RightUpperArm',None,lambda:rot_world(ob,'RightUpperArm','Y',70))
res['hip_flex_100']=test('RightUpperLeg',None,lambda:rot_world(ob,'RightUpperLeg','X',-100))
json.dump(res,open(out,'w'),indent=1);print('DEFORM',json.dumps(res))
