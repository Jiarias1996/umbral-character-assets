"""close-up stills. ex_look.py blend outdir spec.json ; spec list of [name, {shape:w}, view deg, clip|'' , frame, {L:[yaw,pitch],R:..}|null, zoom, dz]"""
import sys,json,os;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np
from mathutils import Matrix,Euler
blend,out,spec=sys.argv[1:4];S=json.load(open(spec));os.makedirs(out,exist_ok=True);SZ=int(os.environ.get('SZ','420'));bpy.ops.wm.open_mainfile(filepath=blend);sc=studio(SZ,SZ,int(os.environ.get('SA','12')),exposure=.1);sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','1'));sc.render.use_persistent_data=False
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];fa=bpy.data.objects.get('UMBRAL_Face');ob.animation_data_clear();BN=ob.data.bones;rest={b.name:np.array(b.matrix_local) for b in BN};par={b.name:b.parent.name if b.parent else None for b in BN}
c=cam(0,1.35,1.58,90,0);c.data.sensor_fit='VERTICAL';sc.camera=c;rig=bpy.data.objects.new('rig',None);bpy.context.collection.objects.link(rig)
area((1.6,-2.2,2.6),(0,0,1.5),120,.8,(1,.94,.86),rig);area((-2,1.4,2.3),(0,0,1.5),110,1.2,(.6,.82,1),rig);area((-.9,-2.0,2.1),(0,0,1.5),45,.45,(.8,.9,1),rig)
import props2;PR={k:props2.make(k) for k in('pistol','shotgun')};K=fa.data.shape_keys.key_blocks if fa else {}
for r in S:
    nm,w,vw,cl,f,gz,zoom,dz=r;fn=f'{out}/{nm}.png'
    if os.path.exists(fn): continue
    for k in K:
        if k.name!='Basis': k.value=w.get(k.name,0)
    for k,o in PR.items():
        for x in o: x.hide_render=not('Pistol' in cl and k=='pistol' or 'Shotgun' in cl and k=='shotgun')
    A=Matrix.Identity(4)
    if cl:
        d=np.load(next(p for p in(f'/home/claude/work/N/arm/{cl}.npz',f'/home/claude/work/N/cmp/{cl}.npz',cl) if os.path.exists(p)));NN=[str(x) for x in d['names']];M={}
        for j,n in enumerate(NN): m=np.eye(4);m[:3,:3]=d['G'][f,j];m[:3,3]=d['H'][f,j];M[n]=m
        for n in NN: p=par[n];pb=ob.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix((np.linalg.inv(rest[n])@M[n] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[n])@np.linalg.inv(M[p])@M[n]).tolist())
        for j,o in enumerate(PR['pistol' if 'Pistol' in cl else 'shotgun']): o.matrix_world=Matrix(M['WeaponSocket_R'].tolist())
        A=Matrix(M['Head'].tolist())@Matrix(rest['Head'].tolist()).inverted()
    else:
        for pb in ob.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    if fa:
        for s in'LR':
            pb=ob.pose.bones['Eye_'+s];pb.rotation_mode='QUATERNION';y,p=(gz or {}).get(s,(gz or {}).get('B',(0,0)));R=np.array(rest['Eye_'+s])[:3,:3];Q=np.array(Euler((math.radians(p),0,math.radians(y)),'XYZ').to_matrix());pb.rotation_quaternion=Matrix((R.T@Q@R).tolist()).to_quaternion()   # yaw + = to her left, pitch + = down
    ct=A@Vector((0,-.05 if zoom>1.6 else .03,1.575+dz));fw=A.to_3x3()@Vector((0,-1,0));yaw=math.atan2(fw.x,-fw.y)+math.radians(vw);e=math.radians(2);q=Vector((math.sin(yaw)*math.cos(e),-math.cos(yaw)*math.cos(e),math.sin(e)));c.data.lens=90*zoom
    c.location=ct+q*1.35;c.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler();rig.location=(ct.x,ct.y,0);rig.rotation_euler=(0,0,yaw);sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
print('DONE')
