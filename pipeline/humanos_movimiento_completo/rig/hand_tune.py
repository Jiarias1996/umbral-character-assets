import sys,json,os,itertools;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear
FING=['Thumb','Index','Middle','Ring','Little']
SEGN={'Thumb':['Metacarpal','Proximal','Distal'],'Index':['Proximal','Intermediate','Distal'],'Middle':['Proximal','Intermediate','Distal'],'Ring':['Proximal','Intermediate','Distal'],'Little':['Proximal','Intermediate','Distal']}
CASCADE={'Index':0.92,'Middle':1.0,'Ring':1.04,'Little':1.08}
def finger_of(n):
    for s in ('Left','Right'):
        for f in FING:
            if n.startswith(s+f): return s+f
class Checker:
    def __init__(self,ob,m):
        self.ob=ob;self.m=m
        names=[g.name for g in m.vertex_groups];N=len(m.data.vertices);W=np.zeros((N,len(names)))
        for v in m.data.vertices:
            for g in v.groups: W[v.index,g.group]=g.weight
        self.segs=[b.name for b in ob.data.bones if finger_of(b.name)];rest=verts_np(m);dom=W.argmax(1)
        self.fv={};self.rad={}
        for s in self.segs:
            j=names.index(s);idx=np.where((dom==j)&(W[:,j]>0.5))[0];self.fv[s]=idx
            b=ob.data.bones[s];a=np.array(b.head_local);c=np.array(b.tail_local);ab=c-a;p=rest[idx]
            if len(p)<4: self.rad[s]=0.004;continue
            t=np.clip(((p-a)@ab)/(ab@ab),0,1);self.rad[s]=float(np.percentile(np.linalg.norm(p-(a+t[:,None]*ab),axis=1),50))*0.85
        # vertex subset for speed: only finger verts
        self.allidx=np.unique(np.concatenate([v for v in self.fv.values() if len(v)]))
        self.base={}
        for p in ob.pose.bones: p.rotation_quaternion=(1,0,0,1) if False else p.rotation_quaternion
        self.base=self._raw(rest_mode=True)[3]
    def coords(self):
        dg=bpy.context.evaluated_depsgraph_get();em=self.m.evaluated_get(dg);mm=em.to_mesh();a=np.empty(len(mm.vertices)*3);mm.vertices.foreach_get('co',a);em.to_mesh_clear();return a.reshape(-1,3)
    def measure(self,side=None):
        b,d,pr,_=self._raw(side=side);return b,d,pr
    def _raw(self,side=None,rest_mode=False):
        if rest_mode:
            saved={p.name:p.rotation_quaternion.copy() for p in self.ob.pose.bones}
            for p in self.ob.pose.bones: p.rotation_quaternion=(1,0,0,0)
        bpy.context.view_layer.update();P=self.coords();bad=0;maxd=0.0;pairs={};inside={}
        segs=[s for s in self.segs if side is None or s.startswith(side)]
        posed={s:(np.array(self.ob.pose.bones[s].head),np.array(self.ob.pose.bones[s].tail)) for s in segs}
        for sA in segs:
            pa=P[self.fv[sA]];fa=finger_of(sA)
            if len(pa)==0: continue
            for sB in segs:
                if finger_of(sB)==fa or sA[:4]!=sB[:4]: continue
                a,c=posed[sB];ab=c-a;t=np.clip(((pa-a)@ab)/(ab@ab),0,1);d=np.linalg.norm(pa-(a+t[:,None]*ab),axis=1)
                pen=self.rad[sB]-d
                base=self.base.get((sA,sB)) if not rest_mode else None
                if base is not None: pen=pen-np.maximum(base,0)   # only penetration beyond what the original mesh already has
                k=pen>0.001
                inside[(sA,sB)]=self.rad[sB]-d
                if k.any():
                    bad+=int(k.sum());maxd=max(maxd,float(pen[k].max()));key='/'.join(sorted((fa,finger_of(sB))));pairs[key]=pairs.get(key,0)+int(k.sum())
        if rest_mode:
            for p in self.ob.pose.bones: p.rotation_quaternion=saved[p.name]
            bpy.context.view_layer.update()
        return bad,maxd,pairs,inside
def _flex_axis(ob,bone):
    b=ob.data.bones.get(bone)
    if b is None: return None
    d=(b.tail_local-b.head_local).normalized();ax=d.cross(Vector((0,0,-1)))
    return ax.normalized() if ax.length>1e-4 else Vector((0,1,0))
def apply_hand(ob,side,amt,tune):
    """Natural hand pose. Each finger curls in its own plane (axis from its rest direction x palm normal),
    with a small cascade (little curls more than index) and tuned abduction/thumb angles."""
    s=1 if side=='Left' else -1
    ts=tune.get(side,{})
    t={}
    if ts:
        kk=min(ts.keys(),key=lambda k:abs(float(k)-amt));t=ts[kk]
    for f in ['Index','Middle','Ring','Little']:
        k=CASCADE[f];ab=t.get('abd_'+f,0.0)
        ax=_flex_axis(ob,f'{side}{f}Proximal')
        if ax is None: continue
        rot_world(ob,f'{side}{f}Proximal','Z',s*ab)
        cf=t.get('curl_'+f,1.0)
        for seg,kk in zip(SEGN[f],(1.0,1.15*cf,0.8*cf)):
            rot_world(ob,f'{side}{f}{seg}',tuple(ax),amt*k*kk)
    th=t.get('thumb',(amt*0.25,amt*0.1,amt*0.3,amt*0.35))
    if t and 'thumb' in t and ts:
        kref=float(min(ts.keys(),key=lambda k:abs(float(k)-amt)))
        if kref>0: th=tuple(x*amt/kref for x in th)
    ax=_flex_axis(ob,f'{side}ThumbProximal')
    if ax is None: return
    rot_world(ob,f'{side}ThumbMetacarpal','X',th[0]);rot_world(ob,f'{side}ThumbMetacarpal','Z',s*th[1])
    rot_world(ob,f'{side}ThumbProximal',tuple(ax),th[2]);rot_world(ob,f'{side}ThumbDistal',tuple(ax),th[3])
def base_pose(ob,arm_fn=None):
    clear(ob)
def tune_hands(ob,m,amts=(8,12,16,30,45,56,64,72,80)):
    C=Checker(ob,m);tune={}
    for side in ('Left','Right'):
        tune[side]={}
        for amt in amts:
            cur={}
            # abduction search for index, ring, little (middle fixed)
            for f,cands in [('Ring',[0,2,4,6,8,10,-2,-4]),('Little',[0,3,6,9,12,15,18,22,-3]),('Index',[0,-2,-4,-6,-8,-10,2]),('Middle',[0,-2,-4,2,4])]*2:
                best=None
                for a in cands:
                    clear(ob);trial=dict(cur);trial['abd_'+f]=a;tt={side:{str(amt):trial}}
                    apply_hand(ob,side,amt,tt);bad,d,pr=C.measure(side)
                    sc=(bad,abs(a))
                    if best is None or sc<best[0]: best=(sc,a)
                cur['abd_'+f]=best[1]
            for f in ('Ring','Little','Middle'):
                best=None
                for cf in (1.0,0.9,0.8,0.7):
                    clear(ob);trial=dict(cur);trial['curl_'+f]=cf;apply_hand(ob,side,amt,{side:{str(amt):trial}});bad,d,pr=C.measure(side)
                    sc=(bad,1-cf)
                    if best is None or sc<best[0]: best=(sc,cf)
                cur['curl_'+f]=best[1]
            # thumb grid
            best=None
            for mx,mz,pf,df in itertools.product([-8,0,6,12],[0,10,20,30],[0,15,30,45],[0,15,30,45]):
                if amt<30 and (mz>10 or pf>15): continue
                clear(ob);trial=dict(cur);trial['thumb']=(mx,mz,pf,df);apply_hand(ob,side,amt,{side:{str(amt):trial}})
                bad,d,pr=C.measure(side)
                closure=(0.5*max(mx,0)+mz+pf+df)/110.0
                target=min(1.0,amt/80.0)
                sc=(bad, abs(closure-target))
                if best is None or sc<best[0]: best=(sc,(mx,mz,pf,df))
            cur['thumb']=best[1]
            clear(ob);apply_hand(ob,side,amt,{side:{str(amt):cur}});bad,d,pr=C.measure(side)
            cur['check']=dict(verts_inside=bad,max_depth_mm=round(d*1000,1),pairs=pr)
            tune[side][str(amt)]=cur
            print("TUNE",side,amt,cur)
    clear(ob)
    return tune
if __name__=='__main__':
    blend=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=blend)
    ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0]
    if ob.animation_data:
        ob.animation_data.action=None
        for tr in ob.animation_data.nla_tracks: tr.mute=True
    t=tune_hands(ob,m)
    def ok(a,lim_v,lim_d): return all(t[s][str(a)]['check']['verts_inside']<=lim_v and t[s][str(a)]['check']['max_depth_mm']<=lim_d for s in t)
    pick=lambda cands,lv,ld: next((a for a in cands if ok(a,lv,ld)),cands[-1])
    amts={'relaxed':pick([16,12,8],2,2.0),'grip':pick([45,30],3,3.0),'fist':pick([80,72,64,56],3,3.5)}
    ob['hand_amts']=json.dumps(amts);print("HANDAMTS",json.dumps(amts))
    ob['hand_tune']=json.dumps({s:{a:{k:v for k,v in d.items() if k!='check'} for a,d in t[s].items()} for s in t})
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("HANDTUNE",json.dumps({s:{a:t[s][a]['check'] for a in t[s]} for s in t}))
