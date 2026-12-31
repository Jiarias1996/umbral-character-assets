import json,numpy as np,glob
H={f'{i:02d}':json.load(open(f'/home/claude/audit/h{i:02d}.json')) for i in range(1,15)}
R={f'{i:02d}':json.load(open(f'/home/claude/audit/r{i:02d}.json')) for i in range(1,6)}
def stat(key,acts=('Walk','Run','Crouch_Walk','Walk_Back')):
    v=[H[n][a][key] for n in H for a in acts if a in H[n] and H[n][a].get(key) is not None];return np.round([min(v),np.median(v),max(v)],3).tolist()
out={}
for k in ['hips_speed_cv','pelvis_yaw_amp_deg','pelvis_roll_amp_deg','pelvis_tilt_amp_deg','chest_yaw_amp_deg','counter_rotation_corr','head_world_pitch_amp_deg','arm_LR_symmetry','leg_LR_symmetry','arm_swing_purity','leg_swing_purity','arm_overlap_lag_f','hips_z_purity','quat_sign_flips','seam_pose_err_deg']:
    out[k]=stat(k)
# cross-character similarity of the same action
for a in ['Walk','Run','Idle','Crouch_Walk','Punch_Cross','Shotgun_Aim']:
    S=np.array([H[n][a]['signature'] for n in H]);S=S-S.mean(1,keepdims=True);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9;C=S@S.T
    iu=np.triu_indices(14,1);out['cross_char_corr_'+a]=np.round([C[iu].min(),np.median(C[iu]),C[iu].max()],3).tolist()
out['robots']={n:{a:{k:R[n][a].get(k) for k in ('hips_speed_mps_mean','hips_speed_cv','hips_z_purity','max_ang_vel_deg_f','max_jerk_deg_f3','frames')} for a in R[n]} for n in R}
json.dump(out,open('/home/claude/audit/summary.json','w'),indent=1)
for k,v in out.items():
    if k!='robots': print(k,v)
for n in R:
    print('R',n,{a:(R[n][a]['frames'],R[n][a]['hips_speed_cv'],R[n][a]['hips_z_purity'] and round(R[n][a]['hips_z_purity'],2),R[n][a]['max_ang_vel_deg_f']) for a in R[n]})
