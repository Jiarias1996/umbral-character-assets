"""Animation forensics: samples every bone of every action and measures why motion reads as artificial.
args: blend out.json kind(human|robot)"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Matrix
blend,out,kind=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
P=ob.pose.bones;names=[b.name for b in ob.data.bones if not any(k in b.name for k in ('Thumb','Index','Middle','Ring','Little','Socket'))]
def sample(act):
    ob.animation_data.action=act;f0,f1=[int(x) for x in act.frame_range];F=[]
    for f in range(f0,f1+1):
        sc.frame_set(f);F.append({n:np.array(P[n].matrix) for n in names})
    return F
def ang(R): # rotation matrix -> rotation vector
    q=Matrix(R[:3,:3].tolist()).to_quaternion();return np.array(q.to_axis_angle()[0])*q.to_axis_angle()[1]
def rel_rot(Ma,Mb):
    a=Matrix(Ma[:3,:3].tolist()).to_quaternion().rotation_difference(Matrix(Mb[:3,:3].tolist()).to_quaternion()).angle;return min(a,2*np.pi-a)
def series_angle(F,n,axis_world):  # signed rotation of bone n about a world axis vs its first frame (via its Y axis projected)
    out=[]
    for fr in F:
        y=fr[n][:3,1];out.append(y)
    return np.array(out)
def euler_series(F,n):
    return np.array([np.array(Matrix(fr[n][:3,:3].tolist()).to_euler('XYZ')) for fr in F])
def purity(x):
    x=np.asarray(x)-np.mean(x)
    if np.std(x)<1e-6 or len(x)<8: return None
    S=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2;S[0]=0;return float(S.max()/S.sum())
def corr(a,b):
    a=np.asarray(a)-np.mean(a);b=np.asarray(b)-np.mean(b);d=np.linalg.norm(a)*np.linalg.norm(b);return float(a@b/d) if d>1e-9 else None
res={}
def all_fcurves(act):
    if hasattr(act,'fcurves'): return list(act.fcurves)
    out=[]
    for L in act.layers:
        for st in L.strips:
            for cb in st.channelbags: out+=list(cb.fcurves)
    return out
for act in bpy.data.actions:
    F=sample(act);n=len(F)
    if n<4: continue
    r={'frames':n}
    # angular velocity / accel / jerk per bone (deg/frame^k), find spikes
    worst=[]
    for b in names:
        q=[Matrix(fr[b][:3,:3].tolist()).to_quaternion() for fr in F]
        w=np.array([min(q[i].rotation_difference(q[i+1]).angle,2*np.pi-q[i].rotation_difference(q[i+1]).angle) for i in range(n-1)])*180/np.pi
        if len(w)<3: continue
        a=np.diff(w);j=np.diff(a) if len(a)>1 else np.zeros(1)
        med=np.median(np.abs(a))+1e-3;spike=float(np.abs(a).max()/med)
        worst.append((b,float(w.max()),float(np.abs(a).max()),float(np.abs(j).max()) if len(j) else 0,spike))
    worst.sort(key=lambda x:-x[3])
    # quaternion sign flips between consecutive keys (Blender interpolates per component -> long-way spins between frames)
    flips=0
    try:
        import itertools
        keyed={}
        for fc in all_fcurves(act):
            if fc.data_path.endswith('rotation_quaternion'):
                keyed.setdefault(fc.data_path,[None]*4)[fc.array_index]=np.array([k.co[1] for k in fc.keyframe_points])
        for dp,comps in keyed.items():
            if any(c is None for c in comps): continue
            Q=np.stack(comps,1);d=(Q[1:]*Q[:-1]).sum(1);flips+=int((d<0).sum())
    except Exception as ex: flips=-1
    r['quat_sign_flips']=flips
    r['max_ang_vel_deg_f']=round(max(x[1] for x in worst),2);r['max_jerk_deg_f3']=round(worst[0][3],2);r['jerk_bone']=worst[0][0]
    # loop seam (cyclic clips): pose difference last vs first, and velocity mismatch
    sm=[(rel_rot(F[0][b],F[-1][b])*180/np.pi,b) for b in names];seam=max(sm)
    r['seam_pose_err_deg']=round(seam[0],2);r['seam_bone']=seam[1]
    # root / hips trajectory
    hb='Hips' if 'Hips' in names else names[1]
    hp=np.array([fr[hb][:3,3] for fr in F]);v=np.linalg.norm(np.diff(hp[:,:2],axis=0),axis=1)*30
    r['hips_speed_mps_mean']=round(float(v.mean()),3);r['hips_speed_cv']=round(float(v.std()/(v.mean()+1e-6)),3)
    r['hips_z_purity']=purity(hp[:,2]);r['hips_x_purity']=purity(hp[:,0])
    if kind=='human':
        e=lambda b:euler_series(F,b)
        try:
            H=e('Hips');C=e('Chest');Hd=e('Head')
            r['pelvis_yaw_amp_deg']=round(float(np.ptp(H[:,2]))*57.3,2);r['pelvis_roll_amp_deg']=round(float(np.ptp(H[:,1]))*57.3,2);r['pelvis_tilt_amp_deg']=round(float(np.ptp(H[:,0]))*57.3,2)
            r['chest_yaw_amp_deg']=round(float(np.ptp(C[:,2]))*57.3,2)
            r['counter_rotation_corr']=corr(H[:,2],C[:,2]-H[:,2])
            r['head_world_pitch_amp_deg']=round(float(np.ptp(Hd[:,0]))*57.3,2)
            # left/right symmetry: correlation of L arm with R arm shifted half a cycle
            la=np.array([fr['LeftUpperArm'][:3,1] for fr in F]);ra=np.array([fr['RightUpperArm'][:3,1] for fr in F])
            ll=np.array([fr['LeftUpperLeg'][:3,1] for fr in F]);rl=np.array([fr['RightUpperLeg'][:3,1] for fr in F])
            h=n//2;r['arm_LR_symmetry']=corr(la[:,1],np.roll(ra[:,1],h));r['leg_LR_symmetry']=corr(ll[:,1],np.roll(rl[:,1],h))
            r['arm_swing_purity']=purity(la[:,1]);r['leg_swing_purity']=purity(ll[:,1])
            # successive breaking of joints: lag (frames) between upper arm and forearm swing
            lf=np.array([fr['LeftLowerArm'][:3,1] for fr in F])
            if np.std(la[:,1])>1e-3 and np.std(lf[:,1])>1e-3:
                cc=[corr(la[:,1],np.roll(lf[:,1],-k)) or 0 for k in range(0,max(2,n//4))];r['arm_overlap_lag_f']=int(np.argmax(cc))
        except KeyError: pass
    if kind=='human' and 'LeftUpperLeg' in names:
        sig=np.array([fr['LeftUpperLeg'][:3,1] for fr in F])[:,1];sa=np.array([fr['LeftUpperArm'][:3,1] for fr in F])[:,1];hz=hp[:,2]
        rs=lambda x:np.interp(np.linspace(0,len(x)-1,32),np.arange(len(x)),x).tolist()
        r['signature']=rs(sig)+rs(sa)+rs(hz-hz.mean())
    res[act.name]=r
json.dump(res,open(out,'w'),indent=1);print('AUDIT_OK',len(res))
