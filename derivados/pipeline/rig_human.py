import sys,json;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from landmarks import human_landmarks
from human_skel import build_armature,bone_viz
from fingers import finger_chains,thumb_chain
src,out=sys.argv[-2],sys.argv[-1]
H=1.70
reset();m=import_glb(src);m.name='UMBRAL_Body';normalize_height(m,H)
# weld
import bmesh
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(m.data);bm.free()
lm=human_landmarks(m,H)
import os
if os.environ.get('CUT_LEGS'):
    # legs fused in the source mesh: remove the thin strip of faces that bridges both legs below the crotch
    cr=lm['meta']['crotch'];bm=bmesh.new();bm.from_mesh(m.data)
    kill=[f for f in bm.faces if ((min(v.co.x for v in f.verts)<-0.001 and max(v.co.x for v in f.verts)>0.001) or min(abs(v.co.x) for v in f.verts)<0.0025) and max(v.co.z for v in f.verts)<cr-0.03 and min(v.co.z for v in f.verts)>0.05]
    bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY');loose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bd=[e for e in bm.edges if e.is_boundary and all(v.co.z<cr-0.01 and abs(v.co.x)<0.06 and v.co.z>0.04 for v in e.verts)]
    r=bmesh.ops.holes_fill(bm,edges=bd,sides=0);nf=r['faces'];tri=bmesh.ops.triangulate(bm,faces=nf);bmesh.ops.recalc_face_normals(bm,faces=tri['faces']);print('CAP faces',len(tri['faces']),'boundary edges',len(bd))
    bm.to_mesh(m.data);bm.free();print('CUT_LEGS faces',len(kill))
from fingers2 import detect_hand,finger_weights
fing={}
for side in ('Left','Right'):
    fing[side]=detect_hand(m,lm,side,H);print("FINGERS",side,[f[0] for f in fing[side]])
ob=build_armature(lm,H)
# add finger bones
bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones
gnames={'Thumb':['Metacarpal','Proximal','Distal'],'Index':['Proximal','Intermediate','Distal'],'Middle':['Proximal','Intermediate','Distal'],'Ring':['Proximal','Intermediate','Distal'],'Little':['Proximal','Intermediate','Distal']}
for side,ch in fing.items():
    for nm,pts in ch:
        par=side+'Hand'
        for i,seg in enumerate(gnames[nm]):
            b=eb.new(f'{side}{nm}{seg}');b.head=Vector(pts[i]);b.tail=Vector(pts[i+1]);b.parent=eb[par];b.use_connect=(i>0);b.align_roll(Vector((0,0,1)));par=b.name
bpy.ops.object.mode_set(mode='OBJECT')
# --- voxel geodesic weights (body bones; fingers handled after) ---
from voxel_weights import geodesic_weights,smooth_weights
fingerbones=[b.name for b in ob.data.bones if any(k in b.name for k in ('Thumb','Index','Middle','Ring','Little'))]
body=[b for b in ob.data.bones if b.use_deform and b.name not in fingerbones]
co=verts_np(m)
me=m.data;me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,np.int64);me.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
import time;t0=time.time()
bl=[(b.name,np.array(b.head_local),np.array(b.tail_local)) for b in body]
import os
LAM=float(os.environ.get('LAM','3.0'))
Wb,D=geodesic_weights(co,F,bl,vox=0.008,alpha=0.5,lam=LAM)
print("GEODESIC secs",round(time.time()-t0,1))
names=[b.name for b in body]+fingerbones
vg={n:i for i,n in enumerate(names)}
N=len(co);W=np.zeros((N,len(names)));W[:,:len(body)]=Wb
for j,n in enumerate(names):
    if n.startswith('Left'): W[co[:,0]<-0.015,j]=0
    if n.startswith('Right'): W[co[:,0]>0.015,j]=0
W=smooth_weights(W,F,iters=3,amt=0.5)
# fingers override
for side,ch in fing.items():
    W=finger_weights(co,W,vg,side,ch,lm,H,gnames)
W=smooth_weights(W,F,iters=2,amt=0.4)
# no cross-finger weights: a finger vertex follows only its own finger (+hand)
fid={}
for n in names:
    for f in ('Thumb','Index','Middle','Ring','Little'):
        if f in n: fid[vg[n]]=n[:n.index(f)+len(f)]
fcols=np.array(sorted(fid))
if len(fcols):
    domf=W[:,fcols].argmax(1);fsum=W[:,fcols].sum(1)
    for r in np.where(fsum>0.35)[0]:
        own=fid[fcols[domf[r]]]
        for c in fcols:
            if fid[c]!=own: W[r,c]=0
if os.environ.get('CUT_LEGS'):
    lowm=co[:,2]<lm['meta']['crotch']-0.02
    for j,n in enumerate(names):
        if any(k in n for k in ('UpperLeg','LowerLeg','Foot','Toes')):
            if n.startswith('Left'): W[lowm&(co[:,0]<0),j]=0
            if n.startswith('Right'): W[lowm&(co[:,0]>0),j]=0
# limit 4, prune, normalize
W[W<0.01]=0
for r in range(N):
    nz=np.nonzero(W[r])[0]
    if len(nz)>4:
        keep=nz[np.argsort(W[r,nz])[-4:]];mask=np.ones(len(names),bool);mask[keep]=False;W[r,mask]=0
s=W.sum(1);zero=np.where(s==0)[0]
print("ZERO_WEIGHT_VERTS",len(zero))
if len(zero):
    # nearest weighted vertex
    from mathutils.kdtree import KDTree
    good=np.where(s>0)[0];kd=KDTree(len(good))
    for i,g in enumerate(good): kd.insert(co[g],i)
    kd.balance()
    for z in zero: _,i,_=kd.find(co[z]);W[z]=W[good[i]]
    s=W.sum(1)
W=W/s[:,None]
for g in list(m.vertex_groups): m.vertex_groups.remove(g)
for j,n in enumerate(names): m.vertex_groups.new(name=n)
for j,n in enumerate(names):
    g=m.vertex_groups[n];idx=np.nonzero(W[:,j])[0]
    for i in idx: g.add([int(i)],float(W[i,j]),'REPLACE')
# parent to armature
mod=m.modifiers.get('Armature') or m.modifiers.new('Armature','ARMATURE');mod.object=ob
m.parent=ob
json.dump(lm,open(out+'_landmarks.json','w'),default=float,indent=1)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
print("SAVED",len(ob.data.bones),"bones")
