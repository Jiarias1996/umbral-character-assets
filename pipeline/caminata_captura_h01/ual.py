import bpy,sys,numpy as np,json;sys.path.insert(0,'/home/claude/scripts')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/home/claude/j-ponzo/gltf-universal-animation-library/glTF/AnimationLibrary_Godot_Standard.gltf')
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];from gait import metrics
for an in('Walk_Loop','Walk_Formal_Loop'):
    a=bpy.data.actions.get(an) or [x for x in bpy.data.actions if an in x.name][0];ob.animation_data.action=a;f0,f1=a.frame_range;fps=bpy.context.scene.render.fps
    M={'hips':'hips','head':'head'}
    for s in'LR': M.update({s+k:v+'.'+s for k,v in dict(ua='upper_arm',fa='forearm',hand='hand',th='thigh',sh='shin',ft='foot',toe='toe').items()})
    n=int((f1-f0)*120/fps);J={k:[] for k in M}
    for i in range(n):
        t=f0+i*fps/120;bpy.context.scene.frame_set(int(t),subframe=t-int(t))
        for k,v in M.items(): J[k].append((ob.matrix_world@ob.pose.bones['DEF-'+v].head)[:])
    J={k:np.concatenate([np.array(v)]*3) for k,v in J.items()};r,ev=metrics(J,120)
    print(an,round(n/120,2),'s',{k:(tuple(round(float(x),1) for x in v) if isinstance(v,tuple) else round(float(v),3)) for k,v in r.items()})
