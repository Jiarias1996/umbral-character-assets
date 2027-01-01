"""Skeleton audit of a rigged human: hierarchy, rest pose, joint centres vs mesh, proportions, local axes / roll,
left-right symmetry, scale, constraints, skin weights.  args: rig.blend out.json"""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,out=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
B=ob.data.bones;co=verts_np(m);R={}
H=float(co[:,2].max()-co[:,2].min());R['height_m']=round(H,3)
R['object_scale']={'armature':list(ob.scale),'mesh':list(m.scale)};R['negative_or_nonuniform_scale']=any(abs(v-1)>1e-4 for v in list(ob.scale)+list(m.scale))
R['constraints']={pb.name:[c.type for c in pb.constraints] for pb in ob.pose.bones if pb.constraints}
R['bones']=len(B);R['deform_bones']=sum(1 for b in B if b.use_deform)
R['hierarchy']={b.name:(b.parent.name if b.parent else None) for b in B}
def hd(n): return np.array(B[n].head_local)
def tl(n): return np.array(B[n].tail_local)
# rest pose: arm elevation from horizontal
for s in ('Left','Right'):
    d=tl(s+'UpperArm')-hd(s+'UpperArm');R[f'rest_{s}_upperarm_elev_deg']=round(math.degrees(math.asin(d[2]/np.linalg.norm(d))),1)
    d2=tl(s+'LowerArm')-hd(s+'LowerArm');R[f'rest_{s}_elbow_bend_deg']=round(math.degrees(math.acos(np.dot(d,d2)/np.linalg.norm(d)/np.linalg.norm(d2))),1)
    d3=tl(s+'UpperLeg')-hd(s+'UpperLeg');d4=tl(s+'LowerLeg')-hd(s+'LowerLeg')
    R[f'rest_{s}_knee_bend_deg']=round(math.degrees(math.acos(np.dot(d3,d4)/np.linalg.norm(d3)/np.linalg.norm(d4))),1)
R['rest_pose_type']='T' if abs(R['rest_Left_upperarm_elev_deg'])<15 else ('A' if R['rest_Left_upperarm_elev_deg']<-25 else 'intermedia')
# joint centres: centroid of the mesh slice perpendicular to the limb at the joint, restricted to that limb's vertices
W={}
for g in m.vertex_groups: W[g.name]=np.zeros(len(co))
for v in m.data.vertices:
    for g in v.groups: W[m.vertex_groups[g.group].name][v.index]=g.weight
def joint_centre(joint_bone,prox_bone,limb_groups,band=0.012):
    J=hd(joint_bone);ax=(tl(joint_bone)-hd(joint_bone));ax/=np.linalg.norm(ax)
    w=sum(W.get(g,np.zeros(len(co))) for g in limb_groups);sel=w>0.3
    p=co[sel];t=(p-J)@ax;sl=p[np.abs(t)<band]
    if len(sl)<8: return None
    c=sl.mean(0);off=(c-J)-ax*np.dot(c-J,ax);r=np.linalg.norm((sl-c)-np.outer((sl-c)@ax,ax),axis=1)
    return {'offset_mm':round(float(np.linalg.norm(off))*1000,1),'offset_vec_mm':[round(float(x)*1000,1) for x in off],'slice_radius_mm':round(float(np.median(r))*1000,1),'offset_pct_radius':round(float(np.linalg.norm(off)/np.median(r))*100,1)}
JC={}
for s in ('Left','Right'):
    JC[s+'_shoulder']=joint_centre(s+'UpperArm',s+'Shoulder',[s+'UpperArm'])
    JC[s+'_elbow']=joint_centre(s+'LowerArm',s+'UpperArm',[s+'UpperArm',s+'LowerArm',s+'LowerArmTwist',s+'ElbowHelper'])
    JC[s+'_wrist']=joint_centre(s+'Hand',s+'LowerArm',[s+'LowerArm',s+'LowerArmTwist',s+'Hand'])
    JC[s+'_hip']=joint_centre(s+'UpperLeg','Hips',[s+'UpperLeg'])
    JC[s+'_knee']=joint_centre(s+'LowerLeg',s+'UpperLeg',[s+'UpperLeg',s+'LowerLeg',s+'KneeHelper'])
    JC[s+'_ankle']=joint_centre(s+'Foot',s+'LowerLeg',[s+'LowerLeg',s+'Foot'])
R['joint_centres']=JC
# proportions vs standard anthropometry (segment length / height, Drillis-Contini as used by Winter)
def L(n): return float(np.linalg.norm(tl(n)-hd(n)))
ref={'UpperArm':0.186,'LowerArm':0.146,'Hand':0.108,'UpperLeg':0.245,'LowerLeg':0.246}
R['proportions']={k:{'len_m':round(L('Left'+k),3),'ratio_H':round(L('Left'+k)/H,3),'ref_ratio_H':v,'dev_pct':round((L('Left'+k)/H/v-1)*100,1)} for k,v in ref.items()}
R['proportions']['shoulder_width']={'len_m':round(float(np.linalg.norm(hd('LeftUpperArm')-hd('RightUpperArm'))),3),'ratio_H':round(float(np.linalg.norm(hd('LeftUpperArm')-hd('RightUpperArm')))/H,3),'ref_ratio_H':0.259}
R['proportions']['hip_width']={'len_m':round(float(np.linalg.norm(hd('LeftUpperLeg')-hd('RightUpperLeg'))),3),'ratio_H':round(float(np.linalg.norm(hd('LeftUpperLeg')-hd('RightUpperLeg')))/H,3),'ref_ratio_H':0.191}
R['upper_to_fore_arm_ratio']=round(L('LeftUpperArm')/L('LeftLowerArm'),3)
# local axes: which local axis is the elbow / knee hinge (flexion) in the rest pose
def ax_of(n,i): return np.array(B[n].matrix_local.to_3x3().col[i])
def hinge_report(n,prox,dist,fwd):
    """ideal hinge = axis about which 'dist' flexes toward fwd: (bone dir) x (fwd)."""
    d=tl(n)-hd(n);d/=np.linalg.norm(d);h=np.cross(d,fwd);h/=np.linalg.norm(h)
    return {'angle_localX_to_hinge_deg':round(math.degrees(math.acos(min(1,abs(np.dot(ax_of(n,0),h))))),1),
            'angle_localZ_to_hinge_deg':round(math.degrees(math.acos(min(1,abs(np.dot(ax_of(n,2),h))))),1),'roll_deg':round(math.degrees(B[n].matrix_local.to_3x3().to_euler().y),1)}
AX={}
for s in ('Left','Right'):
    for n,f in ((s+'UpperArm',(0,-1,0)),(s+'LowerArm',(0,-1,0)),(s+'Hand',(0,0,-1)),(s+'UpperLeg',(0,-1,0)),(s+'LowerLeg',(0,1,0))):
        AX[n]=hinge_report(n,None,None,np.array(f,float))
R['local_axes']=AX
# symmetry: mirror right bones across X and compare heads, tails and local axes
SY={}
for b in B:
    if not b.name.startswith('Left'): continue
    r=b.name.replace('Left','Right',1)
    if r not in B: continue
    mir=np.array([-1,1,1]);dh=np.linalg.norm(hd(b.name)-hd(r)*mir);dt=np.linalg.norm(tl(b.name)-tl(r)*mir)
    Ml=np.array(b.matrix_local.to_3x3());Mr=np.array(B[r].matrix_local.to_3x3());Mm=np.diag(mir)@Mr
    ang=[round(math.degrees(math.acos(min(1,abs(float(np.dot(Ml[:,i],Mm[:,i])))))),1) for i in range(3)]
    SY[b.name]={'head_mm':round(dh*1000,1),'tail_mm':round(dt*1000,1),'axis_mirror_err_deg':ang}
R['symmetry_worst']=sorted(((k,v) for k,v in SY.items()),key=lambda kv:-max(kv[1]['head_mm'],kv[1]['tail_mm']))[:6]
R['symmetry_max_axis_err_deg']=max(max(v['axis_mirror_err_deg']) for v in SY.values())
# weights
cnt=np.array([len([g for g in v.groups if g.weight>1e-4]) for v in m.data.vertices]);sums=np.array([sum(g.weight for g in v.groups) for v in m.data.vertices])
R['weights']={'verts':int(len(co)),'unweighted':int((sums<1e-6).sum()),'sum_min':round(float(sums.min()),4),'sum_max':round(float(sums.max()),4),'max_influences':int(cnt.max()),
              'groups_without_bone':[g.name for g in m.vertex_groups if g.name not in B],'deform_bones_without_verts':[b.name for b in B if b.use_deform and (b.name not in W or W[b.name].max()<0.01)]}
# vertices whose main bone is on the wrong side of the body (x sign), a classic auto-weight error
main=np.array([max(v.groups,key=lambda g:g.weight).group if len(v.groups) else -1 for v in m.data.vertices]);names=[g.name for g in m.vertex_groups]
wrong=0;ex=[]
for i,g in enumerate(main):
    if g<0: continue
    n=names[g]
    if n.startswith('Left') and co[i,0]<-0.02 or n.startswith('Right') and co[i,0]>0.02: wrong+=1;ex.append(n)
R['weights']['verts_main_bone_wrong_side']=wrong
json.dump(R,open(out,'w'),indent=1);print('SKEL_OK')
