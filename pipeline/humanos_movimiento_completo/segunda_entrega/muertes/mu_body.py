"""articulated body of each person for MuJoCo: bone lengths of his rig, convex hull of his own clothes per segment (floor contact), mass from the volume of those hulls."""
import os,sys;from mu_lib import *;import mujoco
from scipy.spatial import ConvexHull
DRV=['Hips','Spine','Chest','UpperChest','Neck','Head']+[F+b for F in('Left','Right') for b in('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes')];DI=[I[b] for b in DRV];KD={b:i for i,b in enumerate(DRV)}
def drv(i):
    while N[i] not in KD: i=par[i]
    return N[i]
PARD={b:(None if b=='Hips' else drv(par[I[b]])) for b in DRV}
base=lambda b:b.replace('Left','').replace('Right','')
# joint type per segment
KIND={'Hips':'free','Spine':'ball','Chest':'ball','UpperChest':'ball','Neck':'ball','Head':'ball','Shoulder':'ball','UpperArm':'ball','LowerArm':'h1','Hand':'h3','UpperLeg':'h3','LowerLeg':'h1','Foot':'ball','Toes':'h1'}
BALL={'Spine':28,'Chest':27,'UpperChest':22,'Neck':34,'Head':30,'Shoulder':20,'UpperArm':102,'Foot':44}
H3={'UpperLeg':((-16,122),(-38,45),(-40,40)),'Hand':((-60,65),(-28,28),(-85,85))}     # about bone x, z, y
H1={'LowerArm':(2,142),'LowerLeg':(-140,-1),'Toes':(-50,20)}
# muscle: stiffness N m / rad at full tone, and the passive damping of a limp joint N m s / rad  (for 75 kg)
TONE={'Spine':420,'Chest':380,'UpperChest':330,'Neck':60,'Head':45,'Shoulder':120,'UpperArm':75,'LowerArm':42,'Hand':9,'UpperLeg':420,'LowerLeg':330,'Foot':230,'Toes':14}
PASS={'Spine':7.,'Chest':6.,'UpperChest':5.,'Neck':.9,'Head':.55,'Shoulder':2.2,'UpperArm':1.1,'LowerArm':.42,'Hand':.10,'UpperLeg':3.6,'LowerLeg':1.5,'Foot':.7,'Toes':.12}
SOFT={'Spine':26.,'Chest':24.,'UpperChest':20.,'Neck':3.2,'Head':2.2,'Shoulder':9.,'UpperArm':1.2,'LowerArm':.5,'Hand':.6,'UpperLeg':3.,'LowerLeg':1.0,'Foot':4.,'Toes':1.2}   # passive elasticity of a limp joint
RSTAR={}     # orientation of reference of each segment (centre of the ball limits), in the axes of its parent
def q2m(M): return Ro.from_matrix(M).as_quat()[...,[3,0,1,2]]
def m2R(q): return Ro.from_quat(np.asarray(q)[...,[1,2,3,0]]).as_matrix()
def rests():
    R={}
    for b in DRV[1:]: R[b]=RR[I[PARD[b]]].T@RR[I[b]]
    ex=lambda d:Ro.from_euler('x',d,degrees=True).as_matrix()          # world x +: leaning back
    for b,d in(('Spine',-7),('Chest',-6),('UpperChest',-4),('Neck',-5),('Head',-4)): p=RR[I[PARD[b]]];R[b]=p.T@ex(d)@RR[I[b]]
    for F,sg in(('Left',1),('Right',-1)):
        b=F+'UpperArm';y0=RR[I[b]][:,1];y1=unit(np.array([sg*.62,-.62,-.48]));Q=Ro.align_vectors([y1],[y0])[0].as_matrix();ax=np.cross(y0,y1);ax/=np.linalg.norm(ax);an=np.arccos(y0@y1);Q=Ro.from_rotvec(ax*an).as_matrix();R[b]=RR[I[PARD[b]]].T@Q@RR[I[b]]
        b=F+'UpperLeg';y0=RR[I[b]][:,1];Q=ex(-50)@Ro.from_euler('y',-sg*12,degrees=True).as_matrix() if KIND['UpperLeg']=='ball' else np.eye(3);R[b]=RR[I[PARD[b]]].T@Q@RR[I[b]]
        b=F+'Foot';R[b]=RR[I[PARD[b]]].T@ex(20)@RR[I[b]]
    return R
RSTAR=rests()
def handskin():
    """rest mesh with the fingers of the relaxed hand"""
    G=RR.copy();L=LOC(RR[None])[0]
    for i in FING: L[i]=IL[i]
    G=GLO(L[None])[0];H=np.array(RH);
    for i in range(2,len(N)): p=par[i];H[i]=H[p]+G[p]@(RR[p].T@(RH[i]-RH[p]))
    M=G@tr(RR);return np.einsum('pb,bij,pbj->pi',SW,M,V[:,None]-RH[None],optimize=True)+SW@H
TRK=('Hips','Spine','Chest','UpperChest')
KG=960.;MT={'01':62,'02':74,'03':60,'04':72,'05':92,'06':112,'07':57,'08':68,'09':84,'10':65,'11':74,'12':60,'13':72,'14':61}   # kg: by build; the sharing out comes from the volumes
def masses():
    """kg per segment from the volume of his own clothes; the trunk cut in slabs at the height of its bones"""
    z=lambda b:RH[I[b]][2];arm=SW[:,[i for i in range(len(N)) if any(k in N[i] for k in('Arm','Hand','Elbow','Thumb','Index','Middle','Ring','Little'))]].sum(1)>.5;hv=lambda P:ConvexHull(P).volume;o={};zh=hc[2]-.05;cut=[zh,z('Spine')+.02,z('Chest'),z('UpperChest'),z('Neck')]
    for b,a,c in zip(TRK,cut,cut[1:]): q=~arm&(V[:,2]>a-.004)&(V[:,2]<c+.004)&(np.abs(V[:,0])<.34);o[b]=hv(V[q])*.80
    dom=SW.argmax(1)
    for F in full.values():
        for b,e in(('UpperLeg','LowerLeg'),('LowerLeg','Foot'),('UpperArm','LowerArm'),('LowerArm','Hand')):
            A,B=RH[I[F+b]],RH[I[F+e]];d=B-A;t=(V-A)@d/(d@d);q=(dom==I[F+b])&(t>.1)&(t<.95);r=np.linalg.norm(V-A-np.outer(t,d),axis=1)[q];o[F+b]=np.pi*np.percentile(r,50)**2*np.linalg.norm(d)*(.85 if b=='LowerLeg' else 1.)
        o[F+'Shoulder']=.0011
    AF=dict(UpperLeg=.125,LowerLeg=.047,UpperArm=.030,LowerArm=.018,Shoulder=.016);tk=sum(o[b] for b in TRK);M_=MT[MUN]
    for F in full.values():
        for b,f in AF.items(): o[F+b]=M_*f*np.clip(o[F+b]/(np.pi*{'UpperLeg':.095,'LowerLeg':.065,'UpperArm':.058,'LowerArm':.045,'Shoulder':9}[b]**2*.4),.8,1.25) if b!='Shoulder' else M_*f
    rest=M_-6.1-2*1.6-sum(o[F+b] for F in full.values() for b in AF)
    for b in TRK: o[b]*=rest/tk
    for F in full.values(): o[F+'Hand']=.45;o[F+'Foot']=.95;o[F+'Toes']=.2
    o['Head']=4.9;o['Neck']=1.2;return o
def hulls():
    Vh=handskin();MAP=np.array([0 if b=='Root' else KD[drv(i)] for i,b in enumerate(N)]);WD=np.zeros((len(V),len(DRV)))
    for i in range(len(N)): WD[:,MAP[i]]+=SW[:,i]
    dom=WD.argmax(1);h=RH[I['Head']];O={}
    for b in DRV:
        j=KD[b];q=(dom==j) if b not in TRK else WD[:,j]>.34;
        if b=='Head': q&=(Vh[:,1]<h[1]+.10)&(np.abs(Vh[:,0])<.115)&(Vh[:,2]>h[2]-.03)        # hair tails sink, the skull does not
        P=Vh[q];
        if len(P)<8: P=Vh[dom==j]
        O[b]=P
    return O
def model(fric=.75,pad=0.,hipball=False):
    KIND['UpperLeg']='ball' if hipball else 'h3';BALL['UpperLeg']=88
    RSTAR.update(rests());HU=hulls();vol={};AS=[];lim=lambda b:np.linalg.norm(RH[I[b]]-RH[I[b]])
    vert=lambda P:' '.join(f'{x:.4f}' for x in P.ravel())
    X={};cap=[]
    for b in DRV:
        P=(HU[b]-RH[I[b]])@RR[I[b]];c=ConvexHull(P);P=P[c.vertices]
        if len(P)>140:   # fewer vertices, same extremes
            g=np.random.default_rng(3).normal(size=(420,3));P=P[np.unique((P@g.T).argmax(0))]
        vol[b]=ConvexHull(P).volume;X[b]=P;AS.append(f'<mesh name="{b}" vertex="{vert(P)}"/>')
    fix={'Hand':.45,'Toes':.18,'Foot':.95,'Head':4.9,'Neck':1.3};ms={}
    ms=masses()
    lim_={}
    seg=dict(UpperArm=('LowerArm',.35,1.),LowerArm=('Hand',0.,1.),UpperLeg=('LowerLeg',.28,1.),LowerLeg=('Foot',0.,1.))
    def rad(b,A,B,t0,t1):
        P=HU[b];d=B-A;t=(P-A)@d/(d@d);q=(t>t0+.08)&(t<t1-.05);return float(np.percentile(np.linalg.norm(P[q]-A-np.outer(t[q],d),axis=1),62)) if q.sum()>5 else .04
    def node(b):
        i=I[b];k=KIND[base(b)];p=PARD[b]
        if p is None: pos=RH[i];qu=q2m(RR[i])
        else: pos=RR[I[p]].T@(RH[i]-RH[I[p]]);qu=q2m(RSTAR[b])
        s=f'<body name="{b}" pos="{pos[0]:.5f} {pos[1]:.5f} {pos[2]:.5f}" quat="{qu[0]:.6f} {qu[1]:.6f} {qu[2]:.6f} {qu[3]:.6f}">'
        bb=base(b);arm={'Hips':0,'Hand':.002,'Toes':.0015,'Head':.008,'Neck':.008,'LowerArm':.006,'Foot':.008,'UpperArm':.012,'Shoulder':.02}.get(bb,.03)
        if k=='free': s+='<freejoint name="Hips"/>'
        elif k=='ball': s+=f'<joint name="{b}" type="ball" range="0 {BALL[bb]}" limited="true" armature="{arm}"/>'
        elif k=='h1': r=H1[bb];s+=f'<joint name="{b}" type="hinge" axis="1 0 0" range="{r[0]} {r[1]}" limited="true" armature="{arm}"/>'
        else:
            for a,ax,r in zip('xzy',('1 0 0','0 0 1','0 1 0'),H3[bb]): s+=f'<joint name="{b}_{a}" type="hinge" axis="{ax}" range="{r[0]} {r[1]}" limited="true" armature="{arm}"/>'
        # floor hull (type 1 hits floor); bodies collide through trimmed capsules (limbs) and hulls (trunk, head)
        trunk=b in('Hips','Spine','Chest','UpperChest','Head')
        s+=f'<geom name="{b}" type="mesh" mesh="{b}" mass="{ms[b]:.3f}" contype="{1 if not trunk else 3}" conaffinity="{0 if not trunk else 4}" friction="{fric} .01 .002"/>'
        if bb in seg:
            e,t0,t1=seg[bb];e=b.replace(bb,e);A,B=RH[i],RH[I[e]];r=rad(b,A,B,t0,t1);a0=RR[i].T@((B-A)*t0);a1=RR[i].T@((B-A)*t1);s+=f'<geom name="c_{b}" type="capsule" fromto="{a0[0]:.4f} {a0[1]:.4f} {a0[2]:.4f} {a1[0]:.4f} {a1[1]:.4f} {a1[2]:.4f}" size="{r:.4f}" mass="0" contype="4" conaffinity="6" friction=".45 .01 .002" solref=".016 1.1" solimp=".6 .95 .012"/>'
        if bb=='Hand':
            c=X[b].mean(0);s+=f'<geom name="c_{b}" type="sphere" pos="{c[0]:.4f} {c[1]:.4f} {c[2]:.4f}" size=".035" mass="0" contype="4" conaffinity="6" friction=".5 .01 .002" solref=".016 1.1" solimp=".6 .95 .012"/>'
        for c in DRV:
            if PARD[c]==b: s+=node(c)
        return s+'</body>'
    ex=[]
    def anc(b): return [] if PARD[b] is None else [PARD[b]]+anc(PARD[b])
    for b in DRV:
        for a in anc(b)[:1]: ex.append((a,b))
    for F in full.values(): ex+=[('UpperChest',F+'UpperArm'),('Chest',F+'UpperArm'),('Spine',F+'UpperLeg'),('Neck',F+'UpperArm'),(F+'LowerArm',F+'Shoulder')]
    ex+=[('LeftUpperLeg','RightUpperLeg'),('UpperChest','Head'),('Hips','Chest'),('Hips','UpperChest'),('Spine','UpperChest')]
    xml=f'''<mujoco><compiler angle="degree" autolimits="true" inertiafromgeom="true" boundmass="0.01" boundinertia="0.0004"/><option timestep="{1/960:.8f}" integrator="implicitfast" cone="elliptic" impratio="3" iterations="30" ls_iterations="20" gravity="0 0 -9.81"/>
<default><geom condim="4" solref=".0065 1.05" solimp=".9 .985 .004" /><joint solreflimit=".015 1.1" solimplimit=".8 .98 .05"/></default><size memory="20M"/><asset>{''.join(AS)}</asset>
<worldbody><geom name="floor" type="plane" size="20 20 1" contype="0" conaffinity="1" friction="{fric} .01 .002"/>{node('Hips')}</worldbody><contact>{''.join(f'<exclude body1="{a}" body2="{b}"/>' for a,b in sorted(set(ex)))}</contact></mujoco>'''
    m=mujoco.MjModel.from_xml_string(xml);return m,ms
# ---- pose <-> qpos
class Map:
    def __init__(s,m): s.m=m;s.qa={};s.da={}
    def q(s,G,P):
        """G n,61,3,3 and P (head of Hips) -> qpos n,nq ; also what hinges cannot hold"""
        m=s.m;n=len(G);Q=np.zeros((n,m.nq));Q[:,:3]=P;Q[:,3:7]=q2m(G[:,I['Hips']]);res={}
        for b in DRV[1:]:
            L=tr(G[:,I[PARD[b]]])@G[:,I[b]];D=RSTAR[b].T@L;k=KIND[base(b)]
            if k=='ball': a=m.jnt_qposadr[m.joint(b).id];q=q2m(D);q*=np.where(q[:,:1]<0,-1,1);Q[:,a:a+4]=q
            elif k=='h1': a=m.jnt_qposadr[m.joint(b).id];e=Ro.from_matrix(D).as_euler('XZY');x=np.unwrap(np.arctan2(D[:,2,1]-D[:,1,2],D[:,1,1]+D[:,2,2]));Q[:,a]=x
            else:
                e=Ro.from_matrix(D).as_euler('XZY')
                for j,c in enumerate('xzy'): Q[:,m.jnt_qposadr[m.joint(f'{b}_{c}').id]]=e[:,j]
        return Q
    def G(s,Q,fing=None):
        """qpos -> G n,61,3,3, P"""
        m=s.m;n=len(Q);G=np.tile(np.eye(3),(n,len(N),1,1));G[:,I['Hips']]=m2R(Q[:,3:7])
        for b in DRV[1:]:
            k=KIND[base(b)]
            if k=='ball': a=m.jnt_qposadr[m.joint(b).id];D=m2R(Q[:,a:a+4])
            elif k=='h1': a=m.jnt_qposadr[m.joint(b).id];D=Ro.from_euler('x',Q[:,a:a+1]).as_matrix()
            else: e=np.stack([Q[:,m.jnt_qposadr[m.joint(f'{b}_{c}').id]] for c in 'xzy'],1);D=Ro.from_euler('XZY',e).as_matrix()
            G[:,I[b]]=G[:,I[PARD[b]]]@RSTAR[b]@D
        G[:,0]=RR[0];return helpers(G,fing),Q[:,:3].copy()
if __name__=='__main__' and len(sys.argv)>1: ms=masses();print(MUN,round(sum(ms.values()),1),[(k,round(v,1)) for k,v in ms.items() if 'Right' not in k][:9])
elif __name__=='__main__':
    m,ms=model();print(MUN,'masa',round(sum(ms.values()),1),{b:round(v,1) for b,v in ms.items() if not b.startswith('Right')});M=Map(m)
    import glob
    lo,hi=None,None
    for c in('Idle','Walk','Run','Cower_Idle','GetUp_Back','GetUp_Front','Knockdown_Back','Injured_Idle','Kick_Round','Punch_Hook','Stealth'):
        f=(f'/home/claude/work/H/{MUN}/cmp/{c}.npz' if MUN!='01' else next(p for p in(W+f'M/cmp/{c}.npz',W+f'PK/{c}.npz') if os.path.exists(p)));d=np.load(f);G=d['G'].astype(float)[::3];H=d['H'].astype(float)[::3];Q=M.q(G,H[:,1]);G2,P=M.G(Q);e=np.degrees(np.linalg.norm(Ro.from_matrix((tr(G)@G2)[:,DI].reshape(-1,3,3)).as_rotvec().reshape(len(G),-1,3),axis=2)).max(0)
        print(c,'err',[(DRV[i],round(e[i],1)) for i in np.argsort(-e)[:4]])
        r={}
        for j in range(1,m.njnt):
            nm=m.joint(j).name;a=m.jnt_qposadr[j]
            if m.jnt_type[j]==1: x=2*np.arccos(np.clip(np.abs(Q[:,a]),0,1));v=(0,np.degrees(x.max()))
            else: v=(np.degrees(Q[:,a].min()),np.degrees(Q[:,a].max()))
            r[nm]=v
        lo={k:min(v[0],(lo or r).get(k,(9,9))[0] if isinstance((lo or r).get(k),tuple) else lo[k]) for k,v in r.items()};hi={k:max(v[1],hi[k] if hi else -999) for k,v in r.items()}
    for j in range(1,m.njnt):
        k=m.joint(j).name
        if not k.startswith('Right'): print(k,'usa',round(lo[k]),round(hi[k]),'limite',np.degrees(m.jnt_range[j]).round())
