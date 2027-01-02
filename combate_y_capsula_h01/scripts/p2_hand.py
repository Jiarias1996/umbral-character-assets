"""close views of a hand: pk_hand.py out.png npz:frame:Left|Right ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from rcommon import *;import numpy as np,os
from mathutils import Matrix
from PIL import Image
out,*jobs=sys.argv[1:];bpy.ops.wm.open_mainfile(filepath='/home/claude/work/FC/base_2k_cara.blend');sc=studio(300,300,8,exposure=.6);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ob.animation_data_clear()
BN=ob.data.bones;rest={b.name:np.array(b.matrix_local) for b in BN};par={b.name:b.parent.name if b.parent else None for b in BN}
c=cam(0,1,0,90);sc.camera=c;l=[area((1,1,1),(0,0,0),12,1) for _ in range(3)];rows=[]
for j in jobs:
    nz,f,F=j.split(':');d=np.load(nz);NN=[str(x) for x in d['names']];f=int(f);M={}
    for i,n in enumerate(NN): m=np.eye(4);m[:3,:3]=d['G'][f,i];m[:3,3]=d['H'][f,i];M[n]=m
    for n in NN: p=par[n];pb=ob.pose.bones[n];pb.rotation_mode='QUATERNION';pb.matrix_basis=Matrix((np.linalg.inv(rest[n])@M[n] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[n])@np.linalg.inv(M[p])@M[n]).tolist())
    y=M[F+'Hand'][:3,1];k=M[F+'IndexProximal'][:3,3]-M[F+'LittleProximal'][:3,3];k-=y*(k@y);k/=np.linalg.norm(k);b=np.cross(y,k)*(1 if F=='Left' else -1);C=M[F+'Hand'][:3,3]+y*.06;im=[]
    for i,(v,up) in enumerate(((b,k),(-b,k),(k,-b),(y,k),(k+.5*y-.6*b,y))):
        v=v/np.linalg.norm(v);z=v;x=np.cross(up,z);x/=np.linalg.norm(x);R=np.stack([x,np.cross(z,x),z],1);m=np.eye(4);m[:3,:3]=R;m[:3,3]=C+v*.62;c.matrix_world=Matrix(m.tolist())
        for q,(o,w) in enumerate(zip(l,(v+.8*up,v-np.cross(up,v),v+np.cross(up,v)))): o.location=Vector((C+w*.6).tolist());o.rotation_euler=(Vector(C.tolist())-o.location).to_track_quat('-Z','Y').to_euler();o.data.size=.5;o.data.energy=(9,4,4)[q]
        sc.render.filepath=f'/tmp/hh{i}.png';bpy.ops.render.render(write_still=True);im.append(np.array(Image.open(f'/tmp/hh{i}.png').convert('RGB')))
    rows.append(np.concatenate(im,1))
Image.fromarray(np.concatenate(rows)).save(out)
