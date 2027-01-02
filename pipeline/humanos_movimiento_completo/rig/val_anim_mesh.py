import sys,json,os;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.bvhtree import BVHTree
blend,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
for tr in ob.animation_data.nla_tracks: tr.mute=True
names=[g.name for g in m.vertex_groups];N=len(m.data.vertices);W=np.zeros((N,len(names)))
for v in m.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
dom=W.argmax(1);par={b.name:(b.parent.name if b.parent else None) for b in ob.data.bones}
def chain(n): return [n]+(chain(par[n]) if par.get(n) else [])
REL={}
def related(a,b):
    k=(a,b)
    if k in REL: return REL[k]
    A=names[a];B=names[b];ca=chain(A);cb=chain(B)
    r=A==B or B in ca[:3] or A in cb[:3] or (par.get(A) and par.get(A)==par.get(B))
    REL[k]=r;return r
E=np.array([e.vertices[:] for e in m.data.edges]);rest=verts_np(m);RL=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1)
polys=[p.vertices[:] for p in m.data.polygons]
def coords():
    dg=bpy.context.evaluated_depsgraph_get();em=m.evaluated_get(dg);mm=em.to_mesh();a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear();return a.reshape(-1,3)
HANDB=lambda n:any(k in n for k in ('Hand','Thumb','Index','Middle','Ring','Little'));NB=0;BB={}
def far_pairs(P):
    t=BVHTree.FromPolygons([tuple(map(float,p)) for p in P],polys,all_triangles=False,epsilon=0.0);n=0;bones=set();global NB;NB=0
    for i,j in t.overlap(t):
        if set(polys[i])&set(polys[j]): continue
        a=dom[polys[i][0]];b=dom[polys[j][0]]
        if not related(a,b):
            n+=1;bones.add(tuple(sorted((names[a],names[b]))))
            if not (HANDB(names[a]) and HANDB(names[b])): NB+=1;BB[tuple(sorted((names[a],names[b])))]=BB.get(tuple(sorted((names[a],names[b]))),0)+1
    return n,bones
base,_=far_pairs(rest);base_b=NB;rep={'rest_far_pairs':base,'rest_body_pairs':base_b}
for act in bpy.data.actions:
    ob.animation_data.action=act;fr=[int(x) for x in act.frame_range];worst=0;st=[];inter=[];pairs={};ib=[];BB.clear()
    for f in range(fr[0],fr[1]+1,2):
        bpy.context.scene.frame_set(f);P=coords()
        L=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);r=L/np.maximum(RL,1e-6);dl=np.abs(L-RL)
        st.append(100*float((((r>1.5)|(r<0.6))&(dl>0.006)).mean()))
        n,b=far_pairs(P);inter.append(n-base);ib.append(NB-base_b)
        for p in b: pairs[p]=pairs.get(p,0)+1
    rep[act.name]=dict(bad_edges_pct_max=round(max(st),3),bad_edges_pct_mean=round(float(np.mean(st)),3),new_far_intersections_max=int(max(inter)),new_far_intersections_mean=round(float(np.mean(inter)),1),top_pairs=sorted(pairs.items(),key=lambda x:-x[1])[:5],body_limb_new_max=int(max(ib)),body_top=sorted(BB.items(),key=lambda x:-x[1])[:4])
print("MESHREP",json.dumps(rep));json.dump(rep,open(out+'_mesh_anim_report.json','w'),indent=1)
