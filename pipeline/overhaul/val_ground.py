"""lowest point of the deformed mesh per action (floor at z=0), for ground penetration."""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
for t in ob.animation_data.nla_tracks: t.mute=True
rest=verts_np(m);base=rest[:,2].min();rep={}
for act in bpy.data.actions:
    ob.animation_data.action=act;mn=9
    for f in range(int(act.frame_range[0]),int(act.frame_range[1])+1,2):
        bpy.context.scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();em=m.evaluated_get(dg);mm=em.to_mesh();a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear()
        z=a.reshape(-1,3)[:,2];mn=min(mn,float(np.percentile(z,0.05)))
    rep[act.name]=round((mn-base)*1000,1)
print('GROUND',json.dumps(rep))
