"""write a retargeted npz as an action on the rig. args: blend_in npz action step blend_out"""
import bpy,sys,numpy as np
from mathutils import Matrix
bi,nz,act,step,bo=sys.argv[-5:];step=int(step);bpy.ops.wm.open_mainfile(filepath=bi);d=np.load(nz);N=[str(x) for x in d['names']];G=d['G'];H=d['H'];L_=len(G)-1
if L_%step:   # odd cycle: resample evenly so the last key is exactly the first pose of the next cycle
    t=np.linspace(0,L_,round(L_/step)+1);i0=np.minimum(t.astype(int),L_-1);w_=t-i0;g=G[i0]*(1-w_)[:,None,None,None]+G[i0+1]*w_[:,None,None,None];U,_,Vt=np.linalg.svd(g);G=U@Vt;H=H[i0]*(1-w_)[:,None,None]+H[i0+1]*w_[:,None,None]
else: G=G[::step];H=H[::step]
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene;sc.render.fps=int(round(float(d['fps'])/step))
if act in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[act])
ob.animation_data_create()
for t in list(ob.animation_data.nla_tracks): ob.animation_data.nla_tracks.remove(t)
a=bpy.data.actions.new(act);a.use_fake_user=True;ob.animation_data.action=a
B=ob.data.bones;par={b.name:b.parent.name if b.parent else None for b in B};rest={b.name:np.array(b.matrix_local) for b in B}
n=len(G);M=np.tile(np.eye(4),(n,len(N),1,1));M[:,:,:3,:3]=G;M[:,:,:3,3]=H;I={k:i for i,k in enumerate(N)}
fr=np.arange(n,dtype=float)
for b in N:
    pb=ob.pose.bones[b];pb.rotation_mode='QUATERNION';p=par[b];i=I[b]
    loc=np.linalg.inv(rest[b])@M[:,i] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[b])@np.linalg.inv(M[:,I[p]])@M[:,i]
    q=np.array([Matrix(x[:3,:3]).to_quaternion()[:] for x in loc])
    for k in range(1,n):
        if q[k]@q[k-1]<0: q[k]*=-1
    pb.keyframe_insert('rotation_quaternion',frame=0)
    if b in('Root','Hips'): pb.keyframe_insert('location',frame=0)
fcs={(f.data_path,f.array_index):f for f in a.layers[0].strips[0].channelbags[0].fcurves}
def put(path,arr):
    for j in range(arr.shape[1]):
        f=fcs[(path,j)];f.keyframe_points.clear();f.keyframe_points.add(n);f.keyframe_points.foreach_set('co',np.c_[fr,arr[:,j]].ravel());f.keyframe_points.foreach_set('interpolation',[1]*n);f.update()
for b in N:
    p=par[b];i=I[b]
    loc=np.linalg.inv(rest[b])@M[:,i] if p is None else np.linalg.inv(np.linalg.inv(rest[p])@rest[b])@np.linalg.inv(M[:,I[p]])@M[:,i]
    q=np.array([Matrix(x[:3,:3]).to_quaternion()[:] for x in loc])
    for k in range(1,n):
        if q[k]@q[k-1]<0: q[k]*=-1
    put(f'pose.bones["{b}"].rotation_quaternion',q)
    if b in('Root','Hips'): put(f'pose.bones["{b}"].location',loc[:,:3,3])
sc.frame_start=0;sc.frame_end=n-1;sc.frame_set(n//3);bpy.context.view_layer.update()
e=max((np.array(ob.pose.bones[b].matrix)[:3,3]-H[n//3,I[b]])@(np.array(ob.pose.bones[b].matrix)[:3,3]-H[n//3,I[b]]) for b in N)**.5
print('BAKE',act,n,'err mm',e*1000);bpy.ops.wm.save_as_mainfile(filepath=bo)
