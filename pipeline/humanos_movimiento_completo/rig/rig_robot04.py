import sys,json;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
src,out=sys.argv[-2],sys.argv[-1];H=2.2
reset();m=import_glb(src);m.name='UMBRAL_Robot04';normalize_height(m,H)
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(m.data);bm.free()
J=dict(
 hips=(0.17,0.165,1.05),torso=(0.17,0.165,1.33),top=(0.17,0.165,2.17),
 L_sh=(0.47,0.135,1.73),L_el=(0.60,0.0,1.43),L_mz=(0.71,-0.56,0.93),
 R_sh=(-0.16,0.17,1.72),R_el=(-0.36,0.09,1.42),R_mz=(-0.80,-0.05,0.92),
 L_hip=(0.44,0.165,1.175),L_kn=(0.53,0.21,0.665),L_an=(0.565,-0.03,0.36),L_toe=(0.64,-0.17,0.04),L_heel=(0.46,0.17,0.0),L_ball=(0.62,-0.15,0.0),
 R_hip=(-0.10,0.18,1.16),R_kn=(-0.185,0.495,0.71),R_an=(-0.21,0.32,0.36),R_toe=(-0.29,0.19,0.04),R_heel=(-0.24,0.54,0.0),R_ball=(-0.28,0.20,0.0))
arm=bpy.data.armatures.new('UMBRAL_Robot04_Rig');ob=bpy.data.objects.new('UMBRAL_Robot04_Rig',arm);bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
def Bn(n,h,t,par=None,conn=False,up=(0,0,1),deform=True):
    b=eb.new(n);b.head=Vector(h);b.tail=Vector(t);b.use_deform=deform
    if par: b.parent=eb[par];b.use_connect=conn
    b.align_roll(Vector(up));return b
Bn('Root',(0,0,0),(0,0.3,0),deform=False)
Bn('Hips',J['hips'],J['torso'],'Root',up=(0,-1,0))
Bn('Torso',J['torso'],J['top'],'Hips',True,up=(0,-1,0))
for s,k in (('Left','L'),('Right','R')):
    Bn(s+'UpperArm',J[k+'_sh'],J[k+'_el'],'Torso',up=(0,0,1))
    Bn(s+'LowerArm',J[k+'_el'],J[k+'_mz'],s+'UpperArm',True,up=(0,0,1))
    Bn(s+'UpperLeg',J[k+'_hip'],J[k+'_kn'],'Hips',up=(0,-1,0))
    Bn(s+'LowerLeg',J[k+'_kn'],J[k+'_an'],s+'UpperLeg',True,up=(0,-1,0))
    Bn(s+'Foot',J[k+'_an'],J[k+'_toe'],s+'LowerLeg',True,up=(0,0,1))
bpy.ops.object.mode_set(mode='OBJECT')
RAD={'Hips':0.19,'Torso':0.21,'LeftUpperArm':0.08,'RightUpperArm':0.08,'LeftLowerArm':0.09,'RightLowerArm':0.12,'LeftUpperLeg':0.07,'RightUpperLeg':0.07,'LeftLowerLeg':0.06,'RightLowerLeg':0.06,'LeftFoot':0.12,'RightFoot':0.12}
bones=[b for b in ob.data.bones if b.use_deform];names=[b.name for b in bones]
co=verts_np(m);N=len(co)
D=np.zeros((N,len(bones)))
for i,b in enumerate(bones):
    a=np.array(b.head_local);c=np.array(b.tail_local);ab=c-a;t=np.clip(((co-a)@ab)/(ab@ab),0,1)
    D[:,i]=np.linalg.norm(co-(a+t[:,None]*ab),axis=1)-RAD[b.name]
near=D.argmin(1)
# islands
bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
seen=np.zeros(N,bool);W=np.zeros((N,len(bones)));stats=dict(whole=0,split=0)
from voxel_weights import smooth_weights
me=m.data;me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,np.int64);me.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
for v0 in range(N):
    if seen[v0]: continue
    st=[v0];seen[v0]=True;isl=[]
    while st:
        j=st.pop();isl.append(j)
        for e in bm.verts[j].link_edges:
            k=e.other_vert(bm.verts[j]).index
            if not seen[k]: seen[k]=True;st.append(k)
    isl=np.array(isl);cnt=np.bincount(near[isl],minlength=len(bones))
    if cnt.max()>=0.85*len(isl):
        W[isl,cnt.argmax()]=1;stats['whole']+=1
    else:
        W[isl,near[isl]]=1;stats['split']+=1
bm.free()
# small blend only on split islands' borders: 1 smoothing iteration then harden toward rigid
Ws=smooth_weights(W,F,iters=1,amt=0.5)
W=np.where(W.max(1,keepdims=True)==1,Ws,W)
W[W<0.15]=0;W/=W.sum(1,keepdims=True)
for j,n in enumerate(names):
    g=m.vertex_groups.new(name=n);idx=np.nonzero(W[:,j])[0]
    for i in idx: g.add([int(i)],float(W[i,j]),'REPLACE')
mod=m.modifiers.new('Armature','ARMATURE');mod.object=ob;m.parent=ob
lm={'Left':{'ankle':J['L_an'],'heel':J['L_heel'],'ball':J['L_ball']},'Right':{'ankle':J['R_an'],'heel':J['R_heel'],'ball':J['R_ball']}}
json.dump(lm,open(out+'_landmarks.json','w'))
infl=(W>0).sum(1)
print("ROBOT_RIG",stats,"rigid_verts_pct",round(100*float((infl==1).mean()),1),"per_bone",{n:int((W.argmax(1)==j).sum()) for j,n in enumerate(names)})
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
