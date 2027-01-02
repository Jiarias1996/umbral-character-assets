"""Penetration depth of limb vertices (arms, hands, legs) into other body parts (torso or other limbs not related).
args: blend out ; writes out_depth_report.json"""
import sys,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.bvhtree import BVHTree
blend,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
names=[g.name for g in m.vertex_groups];N=len(m.data.vertices);W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
dom=np.array([names[i] for i in W.argmax(1)])
def part(n):
    if any(k in n for k in ('Hand','Thumb','Index','Middle','Ring','Little')): return 'hand'+n[:1]
    if 'Arm' in n or 'Shoulder' in n: return 'arm'+n[:1]
    if 'Leg' in n or 'Foot' in n or 'Toes' in n: return 'leg'+n[:1]
    return 'torso'
PT=np.array([part(n) for n in dom]);rv=verts_np(m)
KEEP=np.ones(N,bool)
for i,n in enumerate(dom):
    if n.endswith('UpperArm') or n.endswith('Shoulder') or n.endswith('UpperLeg'):
        b=ob.data.bones[n];h=b.head_local;t=b.tail_local;u=np.dot(rv[i]-np.array(h),np.array(t-h))/max(1e-6,(t-h).length_squared)
        KEEP[i]=u>0.6 and not n.endswith('Shoulder')
polys=[p.vertices[:] for p in m.data.polygons]
GROUPS={'torso':['torso'],'armL':['armL'],'armR':['armR'],'legL':['legL'],'legR':['legR']}
# limb sets tested against targets
TESTS=[('armL','torso'),('armR','torso'),('handL','torso'),('handR','torso'),('armL','legL'),('armR','legR'),('handL','legL'),('handR','legR'),('legL','legR'),('handL','legL'),('armL','armR')]
def coords():
    dg=bpy.context.evaluated_depsgraph_get();em=m.evaluated_get(dg);mm=em.to_mesh();a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear();return a.reshape(-1,3)
tpolys={}
for t in set(x[1] for x in TESTS):
    tpolys[t]=[p for p in polys if all(PT[i]==t for i in p)]
def depth(P,src,tgt,base=None):
    t=BVHTree.FromPolygons([tuple(map(float,p)) for p in P],tpolys[tgt],all_triangles=False);idx=np.where((PT==src)&KEEP)[0][::2];ds=np.zeros(len(idx))
    for k,i in enumerate(idx):
        r=t.find_nearest(Vector(P[i]),0.06)
        if r[0] is None: continue
        loc,nor,fi,dist=r
        if (Vector(P[i])-loc).dot(nor)<0: ds[k]=dist
    return idx,ds
rest=verts_np(m);BASE={}
for s,tg in TESTS:
    i,d=depth(rest,s,tg);BASE[(s,tg)]=dict(zip(i,d))
rep={}
for act in bpy.data.actions:
    for pb in ob.pose.bones: pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0)
    ob.animation_data.action=act;fr=[int(x) for x in act.frame_range];worst={'mm':0,'n10':0,'pair':None,'f':None}
    for f in range(fr[0],fr[1]+1,3):
        bpy.context.scene.frame_set(f);P=coords()
        for s,tg in TESTS:
            i,d=depth(P,s,tg);b=np.array([BASE[(s,tg)].get(j,0) for j in i]);d=np.where(b>0.002,0,d)
            if len(d)==0: continue
            mx=float(np.percentile(d,99.5)) if (d>0).sum()>3 else 0.0;n10=int((d>0.010).sum())
            if mx>worst['mm']/1000: worst=dict(mm=round(mx*1000,1),n10=n10,pair=f'{s}->{tg}',f=f)
    rep[act.name]=worst
print("DEPTHREP",json.dumps(rep));json.dump(rep,open(out+'_depth_report.json','w'),indent=1)
