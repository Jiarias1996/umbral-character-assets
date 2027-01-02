"""rig_h.blend -> base_2k.blend + rig.npz : same corrections that humano 01 got (arm joints centred on the mesh, hinge rolls, helpers, weapon sockets),
with the armpit measured on each body. Bones listed in the order of humano 01.   h_base.py NN"""
import bpy,sys,json,numpy as np
from mathutils import Vector,Matrix
n=sys.argv[-1];W_=f'/home/claude/work/H/{n}/';r0=np.load('/home/claude/work/FC/rig.npz');N0=[str(x) for x in r0['names']];i0={k:i for i,k in enumerate(N0)}
bpy.ops.wm.open_mainfile(filepath=W_+'rig_h.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];me=m.data
co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);B=ob.data.bones;hd=lambda b:np.array(B[b].head_local);R={}
gn=[g.name for g in m.vertex_groups];Wt=np.zeros((len(co),len(gn)))
for v in me.vertices:
    for g in v.groups: Wt[v.index,g.group]=g.weight
# dense samples on the faces: these meshes have few vertices on the sleeves
me.calc_loop_triangles();F=np.array([t.vertices[:] for t in me.loop_triangles]);rg=np.random.default_rng(0);T=co[F];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);k=rg.choice(len(F),150000,p=ar/ar.sum());u=rg.random((150000,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);P=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0])
new={}
for s,sg in(('Left',1),('Right',-1)):
    sh,el,wr=hd(s+'UpperArm'),hd(s+'LowerArm'),hd(s+'Hand');q=P*[sg,1,1]
    # armpit: first x where the vertical line under the arm axis is free from 7 to 30 cm below it
    pit=None
    for x in np.arange(.33,.09,-.004):
        z=q[(np.abs(q[:,0]-x)<.004)&(np.abs(q[:,1]-sh[1])<.05)];c=z[(z[:,2]<sh[2]-.13)&(z[:,2]>sh[2]-.34)]
        if len(c)>=3: pit=x+.004;break
    def sl(a,b,x0,x1,nn=9,rad=.13):
        o=[]
        for x in np.linspace(x0,x1,nn):
            t=(x-abs(a[0]))/(abs(b[0])-abs(a[0]));L=a+(b-a)*t;c=q[(np.abs(q[:,0]-x)<.006)&(np.linalg.norm(q[:,1:]-L[1:],axis=1)<rad)]
            if len(c)>8: e=(np.percentile(c,98,axis=0)+np.percentile(c,2,axis=0))/2;o.append((x,e[1],e[2]))
        o=np.array(o);A=np.c_[o[:,0],np.ones(len(o))];ky,kz=(np.linalg.lstsq(A,o[:,j],rcond=None)[0] for j in(1,2));return lambda x:(ky[0]*x+ky[1],kz[0]*x+kz[1])
    fu=sl(sh,el,pit+.03,abs(el[0])-.03);ff=sl(el,wr,abs(el[0])+.03,abs(wr[0])-.015);xe,xw=abs(el[0]),abs(wr[0]);a,b=fu(xe),ff(xe)
    pit=min(pit,.212);new[s]=[np.array([pit-.017,*fu(pit-.017)]),np.array([xe,(a[0]+b[0])/2,(a[1]+b[1])/2]),np.array([xw,*ff(xw)])];R[s]=dict(axila=round(float(pit),3),hombro_antes=[round(float(x),3) for x in sh],codo_antes=[round(float(x),3) for x in el],muneca_antes=[round(float(x),3) for x in wr])
av=[(a+b)/2 for a,b in zip(new['Left'],new['Right'])];R['asimetria_mm']=[round(float(np.linalg.norm(a-b)*1000),1) for a,b in zip(new['Left'],new['Right'])];R['nuevo']=[[round(float(x),3) for x in a] for a in av]
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones;Fw=Vector((0,-1,0))
def hinge(b): y=(b.tail-b.head).normalized();h=y.cross(Fw).normalized();b.align_roll(h.cross(y))
for s,sg in(('Left',1),('Right',-1)):
    a,b,c=[Vector((sg*p[0],p[1],p[2])) for p in av];ua,la,ha=eb[s+'UpperArm'],eb[s+'LowerArm'],eb[s+'Hand'];ht=ha.tail.copy();ua.head=a;ua.tail=b;la.head=b;la.tail=c;ha.head=c;ha.tail=ht
    for q in(ua,la): hinge(q)
    t=eb[s+'LowerArmTwist'];t.head=b.lerp(c,.45);t.tail=c.copy();t.roll=la.roll;e=eb[s+'ElbowHelper'];e.head=b.copy();e.tail=b+(c-b).normalized()*.06;e.roll=la.roll;eb[s+'KneeHelper'].roll=eb[s+'LowerLeg'].roll
# sockets: the grip of humano 01 in the frame of the knuckles, scaled with the hand
def hframe(h,i,l,mid):
    y=mid-h;L=np.linalg.norm(y);y=y/L;x=i-l;x-=y*(x@y);x/=np.linalg.norm(x);return np.stack([x,y,np.cross(x,y)],1),L
for s in('Left','Right'):
    g=lambda k:r0['head'][i0[s+k]];A,L=hframe(g('Hand'),g('IndexProximal'),g('LittleProximal'),g('MiddleProximal'));j=i0['WeaponSocket_'+s[0]];p=A.T@(g('_')if 0 else r0['head'][j]-g('Hand'))/L;Q=A.T@r0['R'][j]
    e=lambda k:np.array(eb[s+k].head);A2,L2=hframe(e('Hand'),e('IndexProximal'),e('LittleProximal'),e('MiddleProximal'));nm='WeaponSocket_'+s[0]
    b=eb.get(nm) or eb.new(nm);b.parent=eb[s+'Hand'];b.use_deform=False;M=np.eye(4);M[:3,:3]=A2@Q;M[:3,3]=e('Hand')+A2@p*L2;b.head=(0,0,0);b.tail=(0,.08,0);b.matrix=Matrix(M);b.length=.08;R['mano_'+s]=[round(float(L*1000)),round(float(L2*1000))]
if 'Root' not in eb: print('SIN ROOT')
bpy.ops.object.mode_set(mode='OBJECT')
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for p in ob.pose.bones: p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
for i in bpy.data.images:
    if i.size[0]>2048: i.scale(2048,2048);i.pack()
extra=[b.name for b in B if b.name not in i0];miss=[k for k in N0 if k not in B];R['faltan']=miss;R['sobran']=extra
bpy.ops.wm.save_as_mainfile(filepath=W_+'base_2k.blend',compress=True)
nn=[k for k in N0 if k in B];W=np.zeros((len(co),len(nn)),np.float32)
for j,k in enumerate(nn):
    if k in gn: W[:,j]=Wt[:,gn.index(k)]
np.savez(W_+'rig.npz',names=nn,par=[nn.index(B[b].parent.name) if B[b].parent else -1 for b in nn],head=[B[b].head_local[:] for b in nn],tail=[B[b].tail_local[:] for b in nn],R=[np.array(B[b].matrix_local.to_3x3()) for b in nn],v=co,W=W,tri=F)
json.dump(R,open(W_+'base.json','w'),indent=1);print('BASE',n,len(co),len(F),'peso perdido',round(float(1-W.sum(1).min()),4),json.dumps(R))
