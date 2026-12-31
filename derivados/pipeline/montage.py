"""args: blend outdir spec_json ; spec: {H, center_bone, res, size, elev, seq:[[act, ang, step],...]}"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,outdir,spec=sys.argv[-3:];S=json.loads(spec);os.makedirs(outdir,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
H=S.get('H',1.7);res=S.get('res',300);cb=S.get('center_bone','Hips');SZ=S.get('size',H*1.25)
bpy.context.scene.cycles.samples=S.get('samples',12)
PR={}
if 'WeaponSocket_R' in ob.pose.bones:
    import props;PR={'Pistol':props.make('pistol'),'Shotgun':props.make('shotgun')}
k=0;labels=[]
for an,ang,step in S['seq']:
    a=bpy.data.actions[an];ob.animation_data.action=a;n=int(a.frame_range[1])
    for f in range(0,n+1,step):
        bpy.context.scene.frame_set(f)
        for kk,o in PR.items():
            o.hide_render=not an.startswith(kk);o.matrix_world=ob.matrix_world@ob.pose.bones['WeaponSocket_R'].matrix
        rp=ob.matrix_world@ob.pose.bones[cb].head;c=(rp.x,rp.y,S.get('cz',H*0.5))
        p=f"{outdir}/{k:04d}.png";shoot(c,SZ,ang,p,elev_deg=S.get('elev',8),res=res);labels.append(an);k+=1
json.dump(labels,open(outdir+'/labels.json','w'))
