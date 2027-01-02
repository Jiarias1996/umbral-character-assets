"""Contact sheet: per action, frame at fraction, angle. args: blend outdir spec_json"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,outdir,spec=sys.argv[-3:];S=json.loads(spec);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
H=S.get('H',1.7);res=S.get('res',220)
import props
PR={'Pistol':props.make('pistol'),'Shotgun':props.make('shotgun')}
for sh in S['shots']:
    an,fr,ang=sh[:3];zoom=sh[3] if len(sh)>3 else None
    a=bpy.data.actions[an];ob.animation_data.action=a;n=int(a.frame_range[1]);f=int(round(fr*n));bpy.context.scene.frame_set(f)
    for k,o in PR.items():
        o.hide_render=not an.startswith(k)
        if 'WeaponSocket_R' in ob.pose.bones: o.matrix_world=ob.matrix_world@ob.pose.bones['WeaponSocket_R'].matrix
    rp=ob.matrix_world@ob.pose.bones[S.get('center_bone','Hips')].head;c=(rp.x,rp.y,H*0.5)
    if zoom:
        c=tuple(ob.matrix_world@ob.pose.bones['WeaponSocket_R'].head);shoot(c,zoom,ang,f"{outdir}/{an}_{f:02d}_{ang}_z.png",elev_deg=S.get('elev',8),res=res)
    else: shoot(c,H*1.25,ang,f"{outdir}/{an}_{f:02d}_{ang}.png",elev_deg=8,res=res)
