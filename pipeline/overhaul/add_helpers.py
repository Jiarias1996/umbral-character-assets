"""Adds deformation helper bones to a rigged human (no change to existing bones):
 - <Side>LowerArmTwist: carries half of the wrist twist along the distal forearm (fixes candy-wrapper)
 - <Side>ElbowHelper / <Side>KneeHelper: take half of the joint bend so the joint keeps its volume
Weights are moved from the existing bones, so the sum stays 1 and the rest pose does not change.
args: rig.blend out.blend"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Matrix,Quaternion
src,out=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src);ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones
for s in ('Left','Right'):
    la=eb[s+'LowerArm'];h=eb[s+'Hand'];mid=la.head.lerp(la.tail,0.45)
    t=eb.new(s+'LowerArmTwist');t.head=mid;t.tail=la.tail.copy();t.roll=la.roll;t.parent=la;t.use_deform=True
    ua=eb[s+'UpperArm'];e=eb.new(s+'ElbowHelper');e.head=la.head.copy();e.tail=la.head+(la.tail-la.head).normalized()*0.06;e.roll=la.roll;e.parent=ua;e.use_deform=True
    ul=eb[s+'UpperLeg'];ll=eb[s+'LowerLeg'];k=eb.new(s+'KneeHelper');k.head=ll.head.copy();k.tail=ll.head+(ll.tail-ll.head).normalized()*0.06;k.roll=ll.roll;k.parent=ul;k.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT')
B=ob.data.bones;co=verts_np(m);N=len(co)
names=[g.name for g in m.vertex_groups];gid={n:i for i,n in enumerate(names)}
W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
def add_group(n):
    g=m.vertex_groups.new(name=n);names.append(n);gid[n]=len(names)-1;return np.zeros(N)
def seg(bn):
    b=B[bn];return np.array(b.head_local),np.array(b.tail_local)
def ss(u): u=np.clip(u,0,1);return u*u*(3-2*u)
NEW={}
for s in ('Left','Right'):
    # forearm twist: distal part of LowerArm weight goes to the twist bone, ramping from 30 % of the forearm to the wrist
    a,b=seg(s+'LowerArm');ab=b-a;u=((co-a)@ab)/(ab@ab);j=gid[s+'LowerArm']
    frac=0.85*ss((u-0.3)/0.7)*(u<1.08);tw=W[:,j]*frac;W[:,j]-=tw;NEW[s+'LowerArmTwist']=tw
    # elbow / knee helpers: band around the joint, half of the combined weight of both segments
    for joint,up,lo,band in ((s+'ElbowHelper',s+'UpperArm',s+'LowerArm',0.08),(s+'KneeHelper',s+'UpperLeg',s+'LowerLeg',0.07)):
        J=np.array(B[lo].head_local);a2,b2=seg(lo);dr=(b2-a2)/np.linalg.norm(b2-a2);ax=(co-J)@dr;rad=np.linalg.norm((co-J)-np.outer(ax,dr),axis=1)
        f=0.62*np.clip(1-np.abs(ax)/band,0,1)**1.2*(rad<0.14)
        ju,jl=gid[up],gid[lo];tot=W[:,ju]+W[:,jl];f=f*(tot>0.3);take=f*tot
        r=np.where(tot>1e-9,take/np.maximum(tot,1e-9),0);W[:,ju]*=1-r;W[:,jl]*=1-r;NEW[joint]=take
for n,col in NEW.items():
    add_group(n);W=np.concatenate([W,col[:,None]],1)
# keep max 4 influences, normalize
W[W<0.005]=0
for r in range(N):
    nz=np.nonzero(W[r])[0]
    if len(nz)>4:
        keep=nz[np.argsort(W[r,nz])[-4:]];msk=np.ones(W.shape[1],bool);msk[keep]=False;W[r,msk]=0
s_=W.sum(1);W[s_>0]/=s_[s_>0,None]
for vg in list(m.vertex_groups): m.vertex_groups.remove(vg)
for j,n in enumerate(names):
    g=m.vertex_groups.new(name=n);idx=np.nonzero(W[:,j])[0]
    for i in idx: g.add([int(i)],float(W[i,j]),'REPLACE')
print('HELPERS',{n:int((c>0.01).sum()) for n,c in NEW.items()})
bpy.ops.wm.save_as_mainfile(filepath=out)
