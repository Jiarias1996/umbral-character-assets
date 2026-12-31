import json,os,sys
rows=[]
for n in sys.argv[1:]:
    W=os.path.join(os.environ.get('WORK','work'),f'h{n}')
    try:
        f=json.load(open(W+'/fingers_report.json'));p=json.load(open(W+'/poses_report.json'));a=json.load(open(W+'/anim_anim_report.json'));m=json.load(open(W+'/anim_mesh_anim_report.json'));g=json.load(open(W+'/glb_report.json'))
    except Exception as e:
        print(n,'MISSING',e);continue
    hands=open(W+'/hands.txt').read().split('\n')[:2]
    fr=f['results'];fing=f['fingers']
    print(n,'bones',g['joints'],'fingers',fing,'|',' '.join(h.split(' ',2)[2] if len(h.split(' '))>2 else h for h in hands),
      '| finger idle',fr['anim:Idle']['verts_inside_other_finger'],fr['anim:Idle']['max_depth_mm'],'walk',fr['anim:Walk']['verts_inside_other_finger'],fr['anim:Walk']['max_depth_mm'],'grip',fr['pose:Reach_Grip']['verts_inside_other_finger'],fr['pose:Reach_Grip']['max_depth_mm'],
      '| slide',a['Walk']['max_slide_mm'],'| meshWalk bad%',m['Walk']['bad_edges_pct_mean'],'far',m['Walk']['new_far_intersections_mean'],'idleFar',m['Idle']['new_far_intersections_mean'],
      '| squat%',p['poses']['Squat']['stretch_pct'],'| w',g['weight_sum_min'],g['max_influences'])
