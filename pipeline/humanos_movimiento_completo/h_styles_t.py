import json,glob
O={}
for f in glob.glob('/home/claude/work/H/styles_*.json'): O.update(json.load(open(f)))
json.dump(O,open('/home/claude/work/H/styles.json','w'),indent=1)
S=sorted({k[:-3] for k in O},key=lambda s:(s!='Neutral',s))
for k in('FW','ID'):
    F=['hips_pitch','tho_pitch','head_pitch','spine_lean','neck_lean','hips_yaw_s','hips_roll_s','tho_yaw_s','tho_roll_s','head_yaw_s','hip_h','bob_s','sway_s','flex','flex_s','abd','elbow','elbow_s','sh_up','sh_fw','hand_in','toeout','knee_st','knee_sw','lat','cad','speed','stride']
    print(k.ljust(11),' '.join(s[:7].rjust(7) for s in S))
    for f in F: print(f.ljust(11),' '.join((('%.3f' if f in('hip_h','bob_s','sway_s','lat') else '%.2f')%O[s+'_'+k][f]).rjust(7) if f in O.get(s+'_'+k,{}) else '      -' for s in S))
