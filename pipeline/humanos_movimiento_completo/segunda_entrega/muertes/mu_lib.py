"""whole-body retarget of captured takes (falls, lying, getting up) for humano 01: orientation of every segment from the capture, root scaled by leg length.
Contacts are left to gp_solve.py.   Blender axes, character facing -Y, 120 Hz."""
import sys,json,os;os.environ.setdefault("OMP_NUM_THREADS","1");os.environ.setdefault("OPENBLAS_NUM_THREADS","1");sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.spatial.transform import Rotation as Ro,Slerp
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator
W='/home/claude/work/';MUN=os.environ.get('MUN','01');rig=np.load(W+'FC/rig.npz' if MUN=='01' else W+f'H/{MUN}/rig.npz');N=[str(x) for x in rig['names']];I={n:i for i,n in enumerate(N)};par=rig['par'];RH=rig['head'].astype(float);RR=rig['R'].astype(float);V=rig['v'].astype(float);SW=rig['W'].astype(float)
for k in range(len(RR)): u_,_,v_=np.linalg.svd(RR[k]);RR[k]=u_@v_
full={'L':'Left','R':'Right'};tr=lambda a:np.swapaxes(a,-1,-2);eu=lambda o,a:Ro.from_euler(o,np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
hd=lambda b:RH[I[b]];hc=(hd('LeftUpperLeg')+hd('RightUpperLeg'))/2;LEG=np.mean([np.linalg.norm(hd(F+'LowerLeg')-hd(F+'UpperLeg'))+np.linalg.norm(hd(F+'Foot')-hd(F+'LowerLeg')) for F in full.values()])
IDL=np.load(W+'M/cmp/Idle.npz' if MUN=='01' else W+f'H/{MUN}/cmp/Idle.npz');IG=IDL['G'].astype(float);IH=IDL['H'].astype(float)
def sl(A,B,w): return A@Ro.from_rotvec(Ro.from_matrix((tr(A)@B).reshape(-1,3,3)).as_rotvec()*np.broadcast_to(w,A.shape[:-2]).reshape(-1,1)).as_matrix().reshape(A.shape)
def frame(y,x): y=unit(y);x=unit(x-(x*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
def smooth5(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
LOC=lambda G:np.stack([G[:,i] if par[i]<0 else tr(G[:,par[i]])@G[:,i] for i in range(len(N))],1)      # local rotations
def GLO(L):
    G=np.empty_like(L)
    for i in range(len(N)): G[:,i]=L[:,i] if par[i]<0 else G[:,par[i]]@L[:,i]
    return G
def FK(G,P,root):     # P = head of Hips
    H=np.zeros((len(G),len(N),3));H[:,0]=root;H[:,1]=P
    for i in range(2,len(N)): p=par[i];H[:,i]=H[:,p]+G[:,p]@(RR[p].T@(RH[i]-RH[p]))
    return H
IL=LOC(IG[:1])[0]     # locals of the first frame of Idle (fingers, sockets)
FING=[i for i,b in enumerate(N) if any(k in b for k in('Thumb','Index','Middle','Ring','Little'))]
def helpers(G,fing=None):
    """twist, elbow/knee helpers, fingers and sockets from the driven bones. fing: n,61,3,3 locals (default: relaxed hand of Idle)"""
    for F in full.values():
        L_=tr(G[:,I[F+'LowerArm']])@G[:,I[F+'Hand']]@(RR[I[F+'Hand']].T@RR[I[F+'LowerArm']]);q=Ro.from_matrix(L_).as_quat();tw=2*np.arctan2(q[:,1],q[:,3]);tw=(tw+np.pi)%(2*np.pi)-np.pi   # roll of the hand about the forearm
        G[:,I[F+'LowerArmTwist']]=G[:,I[F+'LowerArm']]@Ro.from_rotvec(tw[:,None]*.6*np.array([0,1.,0])).as_matrix()@(RR[I[F+'LowerArm']].T@RR[I[F+'LowerArmTwist']])
        G[:,I[F+'ElbowHelper']]=sl(G[:,I[F+'UpperArm']],G[:,I[F+'LowerArm']],.5);G[:,I[F+'KneeHelper']]=sl(G[:,I[F+'UpperLeg']],G[:,I[F+'LowerLeg']],.5)
    for i,b in enumerate(N):
        if i in FING or 'Socket' in b: G[:,i]=G[:,par[i]]@(IL[i] if fing is None or i not in FING else fing[:,i])
    return G
def hinge(R,u,f,sgn):
    c=np.cross(u,f);w=np.linalg.norm(c,axis=1);loc=np.einsum('nji,nj->ni',R,c);k=w>np.percentile(w,40);a=unit(loc[k].sum(0));return sgn*np.einsum('nij,j->ni',R,a)
def take(name,a,b,stand,mirror=False,face=None,hz=10,pron=20,wflex=0,tw=(.30,.68,1.0),hipoff=0,choff=0,hdoff=0,abd=0,flex=0):
    """stand: (f0,f1) frames where it stands (floor height, sole calibration). face: frame whose pelvis heading becomes -Y."""
    S=Src(f'/home/claude/mocap/cmu/{name}.bvh',heading=np.array([0,-1,0.]));J,R=S.J,S.R
    q=slice(*stand);z=np.median(np.r_[J['Ltoe'][q,2],J['Rtoe'][q,2]])
    for k in J: J[k]=J[k]-[0,0,z]
    smooth(S,hz);J,R=S.J,S.R
    if mirror:
        M=np.array([-1,1,1.]);s_=lambda k:{'L':'R','R':'L'}.get(k[0],k[0])+k[1:];J={s_(k):v*M for k,v in J.items()};R={s_(k):v*M[None,:,None]*M[None,None,:] for k,v in R.items()}
    lt=J['Lth'][face]-J['Rth'][face];ang_=np.arctan2(lt[1],lt[0]);Z=eu('z',-np.degrees(ang_));J={k:v@Z.T for k,v in J.items()};R={k:Z@v for k,v in R.items()}
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));sc=LEG/leg;n=len(J['hips']);T={}
    hipsR=R['hips']@eu('x',hipoff);tho=R['sp3']@eu('x',choff)
    T['Hips']=hipsR@RR[1]
    for k,w in zip(('Spine','Chest','UpperChest'),tw): T[k]=sl(hipsR,tho,np.full(n,w))@RR[I[k]]
    T['Neck']=R['neck1']@eu('x',hdoff*.5)@RR[I['Neck']];T['Head']=R['head']@eu('x',hdoff)@RR[I['Head']]
    for s,F in full.items():
        sg=1 if s=='L' else -1;u=unit(J[s+'fa']-J[s+'ua']);f=unit(J[s+'hand']-J[s+'fa']);h=hinge(R[s+'ua'],u,f,1)
        el=unit(J[s+'ua']-J[s+'cla']);lo=np.einsum('nji,nj->ni',tho,el);e0=unit(np.median(np.einsum('nji,nj->ni',tho,el)[q],0));dq=Ro.align_vectors([e0],[e0])[0].as_matrix()
        cap=np.stack([Ro.align_vectors([v],[e0])[0].as_matrix() for v in lo[::4]]);rv=Ro.from_matrix(cap).as_rotvec()*.6;rv=np.stack([np.interp(np.arange(n),np.arange(n)[::4],rv[:,j]) for j in range(3)],1)   # captured shrug / protraction
        T[F+'Shoulder']=tho@Ro.from_rotvec(rv).as_matrix()@eu('y',sg*14.)@RR[I[F+'Shoulder']]
        M=eu('x',-flex)@eu('y',-sg*abd);th=lambda v:np.einsum('nij,nj->ni',tho,np.einsum('nji,nj->ni',tho,v)@M.T);u,f,h=th(u),th(f),th(h)
        T[F+'UpperArm']=frame(u,h);T[F+'LowerArm']=frame(f,h)
        # the hand: captured orientation relative to the forearm, on our axes
        rl=tr(R[s+'fa'])@R[s+'hand'];T[F+'Hand']=T[F+'LowerArm']@eu('y',sg*pron)@(RR[I[F+'LowerArm']].T@rl@RR[I[F+'LowerArm']])@(RR[I[F+'LowerArm']].T@RR[I[F+'Hand']])@eu('x',-wflex)
        u=J[s+'sh']-J[s+'th'];f=J[s+'ft']-J[s+'sh'];h=hinge(R[s+'th'],u,f,-1);T[F+'UpperLeg']=frame(u,h);T[F+'LowerLeg']=frame(f,h)
        Rf=R[s+'ft'];d=(J[s+'toe']-J[s+'ft'])[q];yw=np.degrees(np.arctan2(d[:,0],-d[:,1]));Cal=Ro.from_matrix(tr(Rf[q])@eu('z',yw)).mean().as_matrix();Q=Rf@Cal
        T[F+'Foot']=Q@eu('x',-4.)@RR[I[F+'Foot']];T[F+'Toes']=Q@RR[I[F+'Toes']]
    G=np.tile(np.eye(3),(n,len(N),1,1));
    for k,v in T.items(): G[:,I[k]]=v
    G[:,0]=RR[0];G=helpers(G);DR=G[:,1]@RR[1].T;P=(J['Lth']+J['Rth'])/2*sc+np.einsum('nij,j->ni',DR,RH[1]-hc)
    JJ={k:v*sc for k,v in J.items()};s_=slice(a,b);o=P[a]*[1,1,0]
    return dict(G=G[s_],P=P[s_]-o,J={k:v[s_]-o for k,v in JJ.items()},R={k:v[s_] for k,v in R.items()},sc=sc,name=name,a=a)
def save(f,G,P,root=None,**x):
    n=len(G);root=np.zeros((n,3)) if root is None else root;G=G.copy();G[:,0]=np.eye(3);H=FK(G,P,root);np.savez(f,names=N,G=G,H=H,fps=120.,travel=float(-root[-1,1]),TV=root[-1]-root[0],**x);return H
