import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
from legpath import leg_paths,joints_from_path
from scipy.cluster.vq import kmeans2
spec=json.load(open(sys.argv[-2]));out=sys.argv[-1];H=spec['H']
reset();m=import_glb(spec['src']);m.name=spec['name'];normalize_height(m,H)
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(m.data);bm.free()
co=verts_np(m);me=m.data;me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,np.int64);me.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
legs=[]
for lmn in spec.get('legs_manual',[]):
    j={k:np.array(v,float) for k,v in lmn.items() if k!='name'};j['name']=lmn['name'];j['heel']=np.array([*j['pad'][:2],0.0]);j['ball']=j['heel'].copy();j['foot']=j['heel'];j['dev']=0.0;j['ang']=0.0;legs.append(j)
if spec.get('n_legs',0) and not legs:
    low=co[co[:,2]<spec.get('foot_z',0.15*H)]
    np.random.seed(1);c,l=kmeans2(low[:,:2],spec['n_legs'],seed=1,minit='++')
    feet=[];pads=[]
    if spec.get('feet'):
        FF=np.array(spec['feet']);l=np.argmin(((low[:,None,:2]-FF[None,:,:2])**2).sum(-1),1)
    for i in range(spec['n_legs']):
        p=low[l==i];feet.append(np.array([*np.median(p[:,:2],0),0.03*H]));pads.append(p)
    paths=leg_paths(co,F,feet,spec['hub'],vox=spec.get('vox',0.02))
    for i,(f,P) in enumerate(zip(feet,paths)):
        j=joints_from_path(P,spec['body_z'],spec.get('ankle_h',0.12*H))
        p=pads[i];j['heel']=np.array([*p[:,:2].mean(0),0.0]);j['ball']=j['heel'].copy()
        legs.append(j)
    # name legs by position: angle around hub; front = -Y
    hub=np.array(spec['hub'])
    for j in legs:
        d=j['foot']-hub;j['ang']=float(np.degrees(np.arctan2(d[0],-d[1])))  # 0=front, +90 = +X (left)
    if not spec.get('feet'): legs.sort(key=lambda j:j['ang'])
    for k,j in enumerate(legs):
        a=j['ang'];side='L' if a>0 else 'R';fb='Front' if abs(a)<60 else ('Back' if abs(a)>120 else 'Mid')
        j['name']=spec.get('leg_names',[None]*len(legs))[k] or f"Leg{k}"
    print("LEGS",[(j['name'],round(j['ang']),np.round(j['hip'],2).tolist(),np.round(j['knee'],2).tolist(),np.round(j['ankle'],2).tolist(),round(j['dev'],2)) for j in legs])
arm=bpy.data.armatures.new(spec['name']+'_Rig');ob=bpy.data.objects.new(spec['name']+'_Rig',arm);bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');eb=arm.edit_bones
RAD={}
def Bn(n,h,t,par=None,conn=False,rad=0.05,deform=True,up=(0,0,1)):
    b=eb.new(n);b.head=Vector(h);b.tail=Vector(t);b.use_deform=deform
    if par: b.parent=eb[par];b.use_connect=conn
    d=(Vector(t)-Vector(h)).normalized();u=Vector(up)
    if abs(d.dot(u))>0.95: u=Vector((0,-1,0))
    b.align_roll(u);RAD[n]=rad;return b
Bn('Root',(0,0,0),(0,0.3,0),deform=False)
for bdef in spec['bones']:
    Bn(bdef['name'],bdef['head'],bdef['tail'],bdef.get('parent'),bdef.get('connect',False),bdef.get('rad',0.06))
for j in legs:
    par=spec.get('leg_parent','Hips');n=j['name']
    Bn(n+'Upper',j['hip'],j['knee'],par,rad=spec.get('leg_rad',0.06))
    Bn(n+'Lower',j['knee'],j['ankle'],n+'Upper',True,rad=spec.get('leg_rad',0.06)*0.9)
    toe=j['ankle']+np.array([0,0,-1])*(j['ankle'][2]-0.01)
    Bn(n+'Foot',j['ankle'],tuple(np.array([j['heel'][0],j['heel'][1],0.01])) if np.linalg.norm(j['heel'][:2]-j['ankle'][:2])>0.03 else tuple(toe),n+'Lower',True,rad=spec.get('foot_rad',0.1))
for bdef in spec.get('post_bones',[]):
    Bn(bdef['name'],bdef['head'],bdef['tail'],bdef.get('parent'),bdef.get('connect',False),bdef.get('rad',0.06))
bpy.ops.object.mode_set(mode='OBJECT')
bones=[b for b in ob.data.bones if b.use_deform];names=[b.name for b in bones]
D=np.zeros((len(co),len(bones)))
for i,b in enumerate(bones):
    a=np.array(b.head_local);c=np.array(b.tail_local);ab=c-a;t=np.clip(((co-a)@ab)/max(ab@ab,1e-9),0,1)
    D[:,i]=np.linalg.norm(co-(a+t[:,None]*ab),axis=1)-RAD[b.name]
near=D.argmin(1)
bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table();N=len(co)
seen=np.zeros(N,bool);W=np.zeros((N,len(bones)));stats=dict(whole=0,split=0)
from voxel_weights import smooth_weights
for v0 in range(N):
    if seen[v0]: continue
    st=[v0];seen[v0]=True;isl=[]
    while st:
        j_=st.pop();isl.append(j_)
        for e in bm.verts[j_].link_edges:
            k=e.other_vert(bm.verts[j_]).index
            if not seen[k]: seen[k]=True;st.append(k)
    isl=np.array(isl);cnt=np.bincount(near[isl],minlength=len(bones))
    if cnt.max()>=spec.get('island_frac',0.8)*len(isl): W[isl,cnt.argmax()]=1;stats['whole']+=1
    else: W[isl,near[isl]]=1;stats['split']+=1
bm.free()
Ws=smooth_weights(W,F,iters=1,amt=0.5);W=np.where(W.max(1,keepdims=True)==1,Ws,W);W[W<0.15]=0;W/=W.sum(1,keepdims=True)
for j_,n in enumerate(names):
    g=m.vertex_groups.new(name=n);idx=np.nonzero(W[:,j_])[0]
    for i in idx: g.add([int(i)],float(W[i,j_]),'REPLACE')
mod=m.modifiers.new('Armature','ARMATURE');mod.object=ob;m.parent=ob
lm={'legs':[{k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in j.items()} for j in legs],'spec':spec}
json.dump(lm,open(out+'_landmarks.json','w'))
print("RIGOK",stats,"rigid%",round(100*float(((W>0).sum(1)==1).mean()),1),{n:int((W.argmax(1)==j_).sum()) for j_,n in enumerate(names)})
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
