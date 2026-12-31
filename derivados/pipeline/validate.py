import sys,json,math;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import POSES
from mathutils.bvhtree import BVHTree
blend,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
names=[g.name for g in m.vertex_groups];N=len(m.data.vertices)
W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
rep={}
infl=(W>0).sum(1);rep['weights']=dict(verts=N,max_influences=int(infl.max()),mean_influences=round(float(infl.mean()),2),sum_min=round(float(W.sum(1).min()),4),sum_max=round(float(W.sum(1).max()),4),unweighted=int((W.sum(1)==0).sum()))
dom=W.argmax(1)
par={b.name:(b.parent.name if b.parent else None) for b in ob.data.bones}
def related(a,b):
    A=names[a];B=names[b]
    if A==B: return True
    chain=lambda n:[n]+(chain(par[n]) if par.get(n) else [])
    ca=chain(A);cb=chain(B)
    return B in ca[:3] or A in cb[:3] or (par.get(A) and par.get(A)==par.get(B))
me=m.data;edges=np.array([e.vertices[:] for e in me.edges])
rest=verts_np(m)
restlen=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
polys=[p.vertices[:] for p in me.polygons]
def posed_coords():
    dg=bpy.context.evaluated_depsgraph_get();em=m.evaluated_get(dg);mm=em.to_mesh()
    a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear();return a.reshape(-1,3)
def intersections(P):
    t=BVHTree.FromPolygons([tuple(map(float,p)) for p in P],polys,all_triangles=False,epsilon=0.0)
    pairs=t.overlap(t);far=0;fv=set()
    for i,j in pairs:
        if set(polys[i])&set(polys[j]): continue
        a=dom[polys[i][0]];b=dom[polys[j][0]]
        if not related(a,b): far+=1;fv.add(polys[i][0])
    return far,fv
rest_far,_=intersections(rest)
rep['rest_far_intersections']=rest_far
rep['poses']={}
sc=bpy.context.scene
for pn,fn in POSES.items():
    fn(ob);bpy.context.view_layer.update()
    P=posed_coords()
    L=np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1);r=L/np.maximum(restlen,1e-6)
    dl=np.abs(L-restlen);bad=((r>1.5)|(r<0.6))&(dl>0.006)
    bybone={}
    for e in np.where(bad)[0]:
        n=names[dom[edges[e,0]]];bybone[n]=bybone.get(n,0)+1
    far,fv=intersections(P)
    rep['poses'][pn]=dict(stretch_pct=round(100*float(((r>1.5)&(dl>0.006)).mean()),3),compress_pct=round(100*float(((r<0.6)&(dl>0.006)).mean()),3),worst_ratio=round(float(r.max()),2),bad_by_bone=dict(sorted(bybone.items(),key=lambda x:-x[1])[:6]),new_far_intersections=far-rest_far)
    import os
    if not os.environ.get('NORENDER'):
        c=P.mean(0);c[2]=(P[:,2].min()+P[:,2].max())/2;sz=max(np.ptp(P[:,0]),np.ptp(P[:,2]))*1.1
        for ang in (0,35,90):
            shoot(tuple(c),sz,ang,f"{out}_{pn}_{ang}.png",elev_deg=8,res=400)
json.dump(rep,open(out+'_report.json','w'),indent=1)
print("REPORT",json.dumps(rep))
