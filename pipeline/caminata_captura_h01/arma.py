"""Armed variants of the captured clips. The legs, the pelvis and the path are the captured ones, untouched; trunk, arms and hands
are re-posed around the weapon with what was measured on a person who really moves armed (100STYLE "Swat"):
the weapon turns as one block with the shoulders, the shoulders turn with the pelvis instead of against it, and the front hand
keeps half of the vertical bounce.    arma.py outdir [clip-filter]"""
import sys,json,os;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
W_=os.environ.get('W_','/home/claude/work/');rig=np.load(W_+'rig.npz');N=[str(x) for x in rig['names']];I={n:i for i,n in enumerate(N)};par=rig['par'];RH=rig['head'];RR=rig['R']
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True);tr=lambda A:np.swapaxes(A,-1,-2)
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def E(seq,a): return Ro.from_euler(seq,a,degrees=True).as_matrix()
def Rz(a): return Ro.from_euler('z',np.atleast_1d(np.asarray(a,float))[:,None],degrees=True).as_matrix()
def ex(v): return Ro.from_rotvec(np.radians(v)).as_matrix()
def lg(R): return np.degrees(Ro.from_matrix(R).as_rotvec())
def sl(A,B,w): return A@ex(lg(tr(A)@B)*np.broadcast_to(np.asarray(w,float),(len(A),))[:,None])
FULL={'L':'Left','R':'Right'};SG={'L':1,'R':-1}
UP=['Spine','Chest','UpperChest','Neck','Head']+[n for n in N if n.startswith(('Left','Right')) and not any(k in n for k in('Leg','Foot','Toes','Knee'))]+['WeaponSocket_L','WeaponSocket_R']
UP=[n for n in N if n in UP];MID=(RH[I['LeftUpperArm']]+RH[I['RightUpperArm']])/2
# ---- which loop each clip leaves and enters
CY={'Idle','Walk','Run','Strafe_Left','Strafe_Right','Stealth'}
SRC={'Walk':'c0702','Run':'r0907','Strafe_Left':'sl','Strafe_Right':'sr','Stealth':'k136'}
ENDS={'Walk_Start':('Idle','Walk'),'Walk_Stop':('Walk','Idle'),'Walk_To_Run':('Walk','Run'),'Run_To_Walk':('Run','Walk'),'Run_Stop':('Run','Idle')}
for a in('90','180'):
    for s in('Left','Right'): ENDS[f'Turn_{s}_{a}']=('Idle','Idle');ENDS[f'Walk_Turn_{s}_{a}']=('Walk','Walk')
ALL=sorted(CY)+sorted(ENDS)
RUNW={'Run':lambda t:t*0+1,'Walk_To_Run':lambda t:smooth(t/.85),'Run_To_Walk':lambda t:1-smooth((t-.1)/.8),'Run_Stop':lambda t:1-smooth((t-.05)/.6)}
def load(n): return np.load(W_+(SRC[n]+'.npz' if n in SRC else f'cmp/{n}.npz'))
def yawof(R,b): f=np.einsum('nij,kj,k->ni',R,RR[b],np.array([0,-1.,0]));return np.degrees(np.unwrap(np.arctan2(f[:,0],-f[:,1])))
class Base:
    def __init__(s,n,cache={}):
        d=load(n);s.n=n;s.G=d['G'];s.H=d['H'];s.L=len(s.G);s.TV=np.array(d['TV']) if 'TV' in d else np.array([0,-float(d['travel']),0]);s.root=d['yaw'] if 'yaw' in d.files else np.zeros(s.L);s.turn=s.root[-1]-s.root[0];s.d=d
        s.T0=s.G[:,I['UpperChest']]@RR[I['UpperChest']].T;s.Hp=s.G[:,I['Hips']]@RR[I['Hips']].T
        s.yt,s.yp=yawof(s.G[:,I['UpperChest']],I['UpperChest']),yawof(s.G[:,I['Hips']],I['Hips'])
        for k in('yt','yp'): y=getattr(s,k);setattr(s,k,y-360*np.round((y[0]-s.root[0])/360))
        s.zt=s.H[:,I['Hips'],2]
        if n in CY: s.lz=gf(s.zt[:-1],.30*120,mode='wrap');s.lz=np.r_[s.lz,s.lz[:1]];s.lt,s.lp=(gf(np.r_[y[:-1]],.30*120,mode='wrap') for y in(s.yt,s.yp));s.lt,s.lp=(np.r_[a,a[:1]] for a in(s.lt,s.lp))
        else:
            a,b=ENDS[n];a,b=Base(a),Base(b);out=[]
            for k,l in(('yt','lt'),('yp','lp'),('zt','lz')):
                tu=0. if k=='zt' else s.turn
                y=getattr(s,k);A,B=getattr(a,k),getattr(b,k);m=150;pa=np.tile(A[:-1],4)[-m:] if 1 else 0;pb=np.tile(B[:-1],4)[1:m+1]+tu;q=gf(np.r_[pa,y,pb],.20*120)[m:-m];e0,e1=getattr(a,l)[-1]-q[0],getattr(b,l)[0]+tu-q[-1];t=np.arange(s.L);out.append(q+e0*(1-smooth(t/40))+e1*smooth((t-(s.L-1-40))/40))
            s.lt,s.lp,s.lz=out
# ---- weapon and hands: the weapon frame is the WeaponSocket_R bone (+Y barrel, +Z up, origin in the grip)
SOCK={s:(RR[I['WeaponSocket_'+s]].T@RR[I[FULL[s]+'Hand']],RR[I['WeaponSocket_'+s]].T@(RH[I[FULL[s]+'Hand']]-RH[I['WeaponSocket_'+s]])) for s in'LR'}   # hand in socket frame
def handof(s,R,p): A,b=SOCK[s];return R@A,p+np.einsum('nij,j->ni',R,b)
def sockof(s,R,p): A,b=SOCK[s];Q=R@A.T;return Q,p-np.einsum('nij,j->ni',Q,b)
AIMB=np.array([[-1,0,0],[0,-1,0],[0,0,1.]]).T   # weapon frame of a barrel that points forward: X right, Y forward, Z up
def gun(yaw,pitch,roll): return E('z',yaw)@E('x',-pitch)@AIMB@E('y',roll)      # + yaw to her left, + pitch muzzle up
def lhand(palm,fing):    # left socket from palm normal and finger direction, in the weapon frame
    x=unit(np.array(palm,float));y=np.array(fing,float);y=unit(y-x*(x@y));return np.stack([x,y,np.cross(x,y)],1)
F_=lambda **k:{a:np.array(b,float) for a,b in k.items()}
REL={'L':F_(Thumb=[7,12,16],Index=[18,25,12],Middle=[22,30,16],Ring=[26,33,18],Little=[28,35,19])}
GR=F_(Thumb=[22,28,30],Index=[12,14,8],Middle=[62,62,40],Ring=[64,62,42],Little=[64,60,42])          # finger along the frame, off the trigger
TRIG=F_(Thumb=[22,28,30],Index=[30,42,18],Middle=[62,62,40],Ring=[64,62,42],Little=[64,60,42])
FORE=F_(Thumb=[10,14,16],Index=[30,42,34],Middle=[34,44,36],Ring=[38,44,36],Little=[42,42,34])
SUP=F_(Thumb=[10,10,10],Index=[46,44,28],Middle=[50,46,30],Ring=[52,46,30],Little=[52,46,30])
cfg=json.load(open(W_+'armas.json'))
for _q,_d in(('GR',GR),('TRIG',TRIG),('FORE',FORE),('SUP',SUP),('REL',REL['L'])):
    _d['Thumb']=np.array(list(_d['Thumb'])[:3]+[0.,0.]);_d.update({k:np.array(v,float) for k,v in cfg.get('dedos',{}).get(_q,{}).items()})
def stance(b,name):
    """targets of one stance along one clip"""
    c=cfg.get(f'{name}@{b.n}') or cfg[name];n=b.L;o={}
    if c.get('carry'):   # pistol carried in the right hand: the captured arms, a little calmer on the armed side
        o['T'],o['Head'],o['Neck']=b.T0,b.G[:,I['Head']]@RR[I['Head']].T,b.G[:,I['Neck']]@RR[I['Neck']].T;idl=Base('Idle')
        o['cl']={s:tr(b.T0)@b.G[:,I[FULL[s]+'Shoulder']] for s in'LR'};A={}
        ua=tr(b.T0)@b.G[:,I['RightUpperArm']];P0=(idl.T0[0].T@idl.G[0,I['RightUpperArm']]);ua=np.tile(P0,(n,1,1))@ex(lg(P0.T@ua)*c['swing']);ua=E('y',c['abd'])@ua
        el=tr(b.G[:,I['RightUpperArm']])@b.G[:,I['RightLowerArm']];el=el@E('x',c['flex'])
        UA=b.T0@ua;LA=UA@el;p0=b.T0;C=b.H[:,I['RightUpperArm']];a=UA[:,:,1]*np.linalg.norm(RH[I['RightLowerArm']]-RH[I['RightUpperArm']]);k=C+a;h=k+LA[:,:,1]*np.linalg.norm(RH[I['RightHand']]-RH[I['RightLowerArm']])
        HR=LA@(RR[I['RightLowerArm']].T@RR[I['RightHand']])@E('y',c['pron'])@E('xz',[c['wflex'],c['wdev']]);o['W']=sockof('R',HR,h);o['pR']=unit(k-(C+h)/2);Z=Rz(b.lt);Q=Z@E('y',-c.get('abdL',0))[None]@tr(Z);C2=b.H[:,I['LeftUpperArm']];tu=lambda v:np.einsum('nij,nj->ni',Q,v);hl=C2+tu(b.H[:,I['LeftHand']]-C2);o['hL']=(Q@b.G[:,I['LeftHand']],hl);o['pL']=unit(C2+tu(b.H[:,I['LeftLowerArm']]-C2)-(C2+hl)/2);o['free']=1.
        o['fR'],o['fL']=GR,REL['L'];return o
    Z=Rz(b.lt);r=lg(tr(Z)@b.T0);hy=(b.yp-b.lp)*c['ky'];r=np.c_[r[:,0]*c['kp'],r[:,1]*c['kr'],hy]
    o['T']=Z@ex(r)@E('x',-c['lean'])[None]@E('z',c['blade'])[None]
    hr=lg(tr(Z)@(b.G[:,I['Head']]@RR[I['Head']].T));o['Head']=Z@ex(hr*np.array(c['kh']))@E('zxy',c['head'])[None];o['Neck']=sl(o['T'],o['Head'],np.full(n,.5))@E('x',c.get('neck',0))[None]
    idl=Base('Idle');o['cl']={s:np.tile(E('yz',c['cl'+s])@(idl.T0[0].T@idl.G[0,I[FULL[s]+'Shoulder']]),(n,1,1)) for s in'LR'}
    # weapon direction: follows the shoulders (ratio f measured on the armed person), pitch does not
    dev=np.c_[r[:,0]*c['fp'],r[:,1]*c['fp'],r[:,2]*c['f']];D=Z@ex(dev);R=D@gun(*c['gun'])[None];C=mid(b,o['T'],o['cl'])
    if c.get('butt'): p=C+np.einsum('nij,j->ni',o['T'],np.array(c['butt']))-np.einsum('nij,j->ni',R,np.array([0,-c['lop'],c.get('bz',0)]))
    else: p=C+np.einsum('nij,j->ni',D,np.array(c['at']))
    # bounce: on the armed person the rear hand keeps almost all of it and the front hand about half, so the muzzle dips as she rises
    bz=b.zt-b.lz;br,bf=c.get('br',1.),c.get('bf',1.);R=R@Ro.from_euler('x',((bf-br)*bz/.27)[:,None]).as_matrix();p=p+np.c_[bz*0,bz*0,(br-1)*bz]
    o['W']=(R,p);o['L']=c['left'];o['hL']=None;o['left']=(np.array(c['left'][0]),lhand(*c['left'][1:]));o['pR']=np.einsum('nij,j->ni',Z,unit(np.array(c['pR'],float)));o['pL']=np.einsum('nij,j->ni',Z,unit(np.array(c['pL'],float)));o['free']=0.
    o['fR']=TRIG if c.get('trig') else GR;o['fL']=SUP if 'Pistol' in name else FORE;return o
def chain(b,T):
    """trunk rotations and joint positions up to the clavicles"""
    G={};H={};Hi=b.G[:,I['Hips']]@RR[I['Hips']].T
    for k,w in zip(('Spine','Chest','UpperChest'),(.30,.68,1.)): G[k]=sl(Hi,T,np.full(b.L,w))@RR[I[k]]
    def head(k):
        if k in H: return H[k]
        p=N[par[I[k]]];P=b.H[:,I['Hips']] if p=='Hips' else head(p);Q=b.G[:,I['Hips']] if p=='Hips' else G[p];H[k]=P+np.einsum('nij,kj,k->ni',Q,RR[I[p]],RH[I[k]]-RH[I[p]]);return H[k]
    return G,H,head
def mid(b,T,cl):
    G,H,head=chain(b,T);q=[]
    for s in'LR': G[FULL[s]+'Shoulder']=T@cl[s];q.append(head(FULL[s]+'UpperArm'))
    return (q[0]+q[1])/2
def lefthand(o):
    if o.get('hL') is not None: return o['hL']
    R,p=o['W'];q,A=o['left'];return handof('L',R@A,p+np.einsum('nij,j->ni',R,q) if q.ndim==1 else p+np.einsum('nij,nj->ni',R,q))
def blend(a,b_,w):
    """from stance a to stance b"""
    w=np.broadcast_to(np.asarray(w,float),(len(a['T']),));o={k:sl(a[k],b_[k],w) for k in('T','Head','Neck')};o['cl']={s:sl(a['cl'][s],b_['cl'][s],w) for s in'LR'};v=w[:,None]
    o['W']=(sl(a['W'][0],b_['W'][0],w),a['W'][1]*(1-v)+b_['W'][1]*v);A,B=lefthand(a),lefthand(b_)
    if a['free']==b_['free']==0.:   # both hands stay on the weapon
        o['left']=(a['left'][0]*(1-v)+b_['left'][0]*v,sl(np.tile(a['left'][1],(len(w),1,1)),np.tile(b_['left'][1],(len(w),1,1)),w));o['hL']=None;o['free']=0.
    else: o['hL']=(sl(A[0],B[0],w),A[1]*(1-v)+B[1]*v);o['free']=a['free']*(1-w)+b_['free']*w
    for k in('pR','pL'): o[k]=unit(a[k]*(1-v)+b_[k]*v)
    for k in('fR','fL'): o[k]={f:np.atleast_2d(a[k][f])*(1-v)+np.atleast_2d(b_[k][f])*v for f in a[k]}
    return o
INFO={}
def pose(b,o):
    """trunk, arms by two-bone IK to the weapon, fingers"""
    n=b.L;G=b.G.copy();H=b.H.copy();T=o['T'];g,h,head=chain(b,T);g['Neck'],g['Head']=o['Neck']@RR[I['Neck']],o['Head']@RR[I['Head']];tg={'R':handof('R',*o['W']),'L':lefthand(o)};info={}
    for s,F in FULL.items():
        g[F+'Shoulder']=T@o['cl'][s];A=head(F+'UpperArm');R,p=tg[s];a=np.linalg.norm(RH[I[F+'LowerArm']]-RH[I[F+'UpperArm']]);c=np.linalg.norm(RH[I[F+'Hand']]-RH[I[F+'LowerArm']]);d=p-A;D=np.linalg.norm(d,axis=1);info['alcance '+s]=float((D/(a+c)).max())
        # a far target first pulls the shoulder blade forward
        lim=(a+c)*.985;need=np.clip(D-lim,0,.09);sh=head(F+'Shoulder');v=A-sh;u=v+unit(d)*need[:,None];ax=np.cross(v,u);an=np.degrees(np.arctan2(np.linalg.norm(ax,axis=1),(v*u).sum(1)));g[F+'Shoulder']=ex(unit(ax+1e-9)*an[:,None])@g[F+'Shoulder'];h.pop(F+'UpperArm');A=head(F+'UpperArm');d=p-A;D=np.linalg.norm(d,axis=1);info['tras hombro '+s]=float((D/(a+c)).max())
        D=np.minimum(D,(a+c)*.9985);e=unit(d);x=(a*a-c*c+D*D)/(2*D);hh=np.sqrt(np.maximum(a*a-x*x,0));pl=o['p'+s];pl=unit(pl-(pl*e).sum(1,keepdims=True)*e);k=A+e*x[:,None]+pl*hh[:,None];q=A+e*D[:,None]
        # hinge axis: as in the rest pose, X of the upper arm is perpendicular to the plane of the arm
        hx=unit(np.cross(k-A,q-k));z0=RR[I[F+'UpperArm']];fr=lambda y:(lambda y:np.stack([hx*sgx[s],y,np.cross(hx*sgx[s],y)],-1))(unit(y))
        g[F+'UpperArm']=fr(k-A);g[F+'LowerArm']=fr(q-k);h[F+'LowerArm']=k;h[F+'Hand']=q;g[F+'Hand']=R;info['muñeca '+s]=float(np.degrees(np.arccos(np.clip((g[F+'LowerArm'][:,:,1]*R[:,:,1]).sum(1),-1,1))).max())
        rl=tr(g[F+'LowerArm']@(RR[I[F+'LowerArm']].T@RR[I[F+'Hand']]))@R;tw=2*np.degrees(np.arctan2(Ro.from_matrix(rl).as_quat()[:,1],Ro.from_matrix(rl).as_quat()[:,3]));tw=(tw+180)%360-180;info['giro antebrazo '+s]=(round(float(tw.min())),round(float(tw.max())))
        g[F+'LowerArmTwist']=g[F+'LowerArm']@ex(np.c_[tw*0,tw*.6,tw*0])@(RR[I[F+'LowerArm']].T@RR[I[F+'LowerArmTwist']]);g[F+'ElbowHelper']=sl(g[F+'UpperArm'],g[F+'LowerArm'],np.full(n,.5))
        for nm,cc in o['f'+s].items():
            cc=np.atleast_2d(cc);prev=g[F+'Hand'];pb=F+'Hand'
            for j,x in enumerate(('Metacarpal','Proximal','Distal') if nm=='Thumb' else('Proximal','Intermediate','Distal')): k_=F+nm+x;prev=prev@(RR[I[pb]].T@RR[I[k_]])@Ro.from_euler('x',-np.broadcast_to(cc[:,j],(n,))[:,None],degrees=True).as_matrix()@(Ro.from_euler('yz',np.broadcast_to(cc[:,3:5],(n,2)),degrees=True).as_matrix() if j==0 and cc.shape[1]>3 else np.eye(3));g[k_]=prev;pb=k_
        g['WeaponSocket_'+s]=g[F+'Hand']@(RR[I[F+'Hand']].T@RR[I['WeaponSocket_'+s]])
    for k in UP: G[:,I[k]]=g[k];H[:,I[k]]=head(k)
    return G,H,info
# sign of the hinge axis, read from the base clips so that the elbow mesh bends the right way
_b=Base('Idle');sgx={}
for s,F in FULL.items(): k=_b.H[:,I[F+'LowerArm']];hx=np.cross(k-_b.H[:,I[F+'UpperArm']],_b.H[:,I[F+'Hand']]-k);sgx[s]=float(np.sign((hx*_b.G[:,I[F+'UpperArm'],:,0]).sum(1).mean()))
def save(path,b,G,H,**k):
    e={x:b.d[x] for x in('fps','TV','travel','yaw','turn') if x in b.d.files};np.savez(path,names=N,G=G,H=H,**e,**k)
def variant(n,w):
    """w: Pistol_Low, Pistol_Aim, Shotgun_Low, Shotgun_Aim"""
    b=Base(n);o=stance(b,w)
    if w+'_Run' in cfg and n in RUNW: o=blend(o,stance(b,w+'_Run'),RUNW[n](np.arange(b.L)/(b.L-1)))
    return b,*pose(b,o)
NOAIM={'Run','Walk_To_Run','Run_To_Walk','Run_Stop'}
if __name__=='__main__':
    out=sys.argv[1];flt=sys.argv[2].split(',') if len(sys.argv)>2 else None;os.makedirs(out,exist_ok=True)
    for w in('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim'):
        for n in ALL:
            k=f'{w}_{n}'
            if (w.endswith('Aim') and n in NOAIM) or (flt and k not in flt): continue
            b,G,H,i=variant(n,w);save(f'{out}/{k}.npz',b,G,H);print(k,b.L-1,{a:(round(v,2) if isinstance(v,float) else v) for a,v in i.items()},flush=True)
