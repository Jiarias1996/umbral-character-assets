import sys,json,os;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
blend,out,lmfile=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend);lm=json.load(open(lmfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
sc=bpy.context.scene
for tr in ob.animation_data.nla_tracks: tr.mute=True
rep={}
for act in bpy.data.actions:
    ob.animation_data.action=act
    fr=[int(x) for x in act.frame_range];slides={'Left':[],'Right':[]};lowest=[];prev={}
    for f in range(fr[0],fr[1]+1):
        sc.frame_set(f)
        for s in ('Left','Right'):
            pb=ob.pose.bones[s+'Foot'];M=ob.matrix_world@pb.matrix
            heel_local=pb.bone.matrix_local.inverted()@Vector(lm[s]['heel'])
            heel=M@heel_local;ball=M@(pb.bone.matrix_local.inverted()@Vector(lm[s]['ball']))
            tip=ball
            pts={'heel':heel,'ball':ball}
            lowest.append(min(heel.z,ball.z,tip.z))
            for k,p in pts.items():
                key=(s,k)
                contact=p.z<(Vector(lm[s][k]).z+0.008)
                if contact and key in prev and prev[key][1]:
                    d=(Vector((p.x,p.y))-Vector((prev[key][0].x,prev[key][0].y))).length
                    slides[s].append(d)
                prev[key]=(p.copy(),contact)
    rep[act.name]=dict(frames=fr,max_slide_mm=round(1000*max(slides['Left']+slides['Right']+[0]),1),mean_slide_mm=round(1000*float(np.mean(slides['Left']+slides['Right'] or [0])),2),contact_samples=len(slides['Left']+slides['Right']),min_foot_z_mm=round(1000*min(lowest),1))
print("ANIMREP",json.dumps(rep))
json.dump(rep,open(out+'_anim_report.json','w'),indent=1)
HH=float(os.environ.get('HH','1.7'));CEN=(0,0,HH/2);SZ=HH*1.15
NF=int(bpy.data.actions['Walk'].frame_range[1])
if not os.environ.get('NORENDER'):
    act=bpy.data.actions['Walk_InPlace'];ob.animation_data.action=act
    for f in range(0,NF,NF//8):
        sc.frame_set(f);shoot(CEN,SZ,90,f"{out}_walk_{f:02d}.png",elev_deg=5,res=300)
    sc.frame_set(8);shoot(CEN,SZ,35,f"{out}_walk34_08.png",elev_deg=8,res=300)
    sc.frame_set(0);shoot(CEN,SZ,0,f"{out}_walk_front_00.png",elev_deg=5,res=300)
    act=bpy.data.actions['Idle'];ob.animation_data.action=act
    for f in (0,45):
        sc.frame_set(f);shoot(CEN,SZ,20,f"{out}_idle_{f:02d}.png",elev_deg=5,res=300)
