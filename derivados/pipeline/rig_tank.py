import sys,json,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
src,out=sys.argv[-2],sys.argv[-1];H=1.5
reset();m=import_glb(src);m.name='UMBRAL_Robot05';normalize_height(m,H)
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(m.data);bm.free()
co=verts_np(m);N=len(co)
bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
seen=np.zeros(N,bool);isl=[]
for v0 in range(N):
    if seen[v0]: continue
    st=[v0];seen[v0]=True;c=[]
    while st:
        j=st.pop();c.append(j)
        for e in bm.verts[j].link_edges:
            k=e.other_vert(bm.verts[j]).index
            if not seen[k]: seen[k]=True;st.append(k)
    isl.append(np.array(c))
bm.free()
wheels=[]
for c in isl:
    p=co[c];mn=p.min(0);mx=p.max(0);ext=mx-mn
    if len(c)<40: continue
    if ext[2]<0.08 or ext[2]>0.7: continue
    if abs(ext[1]-ext[2])/max(ext[1],ext[2])>0.25: continue
    if ext[0]>1.3*ext[2]: continue
    cen=(mn+mx)/2
    if cen[2]>0.7 or abs(cen[0])<0.8: continue
    # circularity: radial spread in yz
    r=np.linalg.norm(p[:,1:]-cen[1:],axis=1)
    wheels.append(dict(idx=c,cen=cen,rad=float(ext[2]/2),w=float(ext[0])))
# merge wheel islands sharing nearly same center (hub + rim)
groups=[]
for w in sorted(wheels,key=lambda w:-w['rad']):
    for g in groups:
        if np.linalg.norm(g['cen'][1:]-w['cen'][1:])<0.04 and abs(g['cen'][0]-w['cen'][0])<0.25: g['idx']=np.concatenate([g['idx'],w['idx']]);break
    else: groups.append(dict(w))
groups.sort(key=lambda g:(np.sign(g['cen'][0]),g['cen'][1]))
print("WHEELS",len(groups),[(round(g['cen'][0],2),round(g['cen'][1],2),round(g['cen'][2],2),round(g['rad'],2),len(g['idx'])) for g in groups])
arm=bpy.data.armatures.new('UMBRAL_Robot05_Rig');ob=bpy.data.objects.new('UMBRAL_Robot05_Rig',arm);bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
def Bn(n,h,t,par=None,deform=True,up=(0,0,1)):
    b=eb.new(n);b.head=Vector(h);b.tail=Vector(t);b.use_deform=deform
    if par: b.parent=eb[par]
    b.align_roll(Vector(up));return b
Bn('Root',(0,0,0),(0,0.3,0),deform=False)
Bn('Hull',(0,0,0.45),(0,0,1.2),'Root',up=(0,-1,0))
# eye/sensor on top front: highest verts near x=0 and y<0
top=co[(np.abs(co[:,0])<0.15)&(co[:,2]>1.1)&(co[:,1]<-0.2)]
eye=top.mean(0) if len(top) else np.array([0,-0.4,1.2])
Bn('Eye',tuple(eye-np.array([0,0,0.08])),tuple(eye+np.array([0,0,0.08])),'Hull',up=(0,-1,0))
names=['Hull','Eye']
for i,g in enumerate(groups):
    side='L' if g['cen'][0]>0 else 'R';n=f'Wheel{side}{i:02d}';c=g['cen']
    Bn(n,tuple(c),tuple(c+np.array([0.12 if side=='L' else -0.12,0,0])),'Hull',up=(0,0,1));names.append(n);g['name']=n
bpy.ops.object.mode_set(mode='OBJECT')
W=np.zeros((N,len(names)));W[:,0]=1
ed=np.linalg.norm(co-eye,axis=1)<0.09;W[ed]=0;W[ed,1]=1
for i,g in enumerate(groups): W[g['idx']]=0;W[g['idx'],2+i]=1
for j,n in enumerate(names):
    gr=m.vertex_groups.new(name=n);idx=np.nonzero(W[:,j])[0]
    for i in idx: gr.add([int(i)],1.0,'REPLACE')
mod=m.modifiers.new('Armature','ARMATURE');mod.object=ob;m.parent=ob
json.dump({'wheels':[dict(name=g['name'],rad=g['rad'],cen=g['cen'].tolist()) for g in groups],'eye':eye.tolist()},open(out+'_landmarks.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("TANKOK",len(names))
