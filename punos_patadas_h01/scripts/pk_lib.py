"""punches and kicks of humano 01 (Blender axes, facing -Y, 120 Hz): retarget from gp_lib.take, feet pinned on the ball, two-bone legs, fists, arms out of the body and the face.
A clip keeps the captured pelvis, trunk, arms and legs; the feet are re-anchored on the footprints of the guard so nothing slides and every clip joins every other."""
from gp_lib import *
from scipy.ndimage import maximum_filter1d
PK=W+'PK/'
AR=rig['tail'].astype(float)
def sidebones(F): return [i for i,b in enumerate(N) if b.startswith(F) and any(k in b for k in('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little','Elbow'))]
# ---- fist: every finger curls about its own hinge, the thumb crosses over index and middle
CURL=dict(Proximal=72,Intermediate=98,Distal=58)
def fist(k=1.,thumb=None):
    L=IL.copy();th=thumb or dict(Metacarpal=(-4,0,37),Proximal=(-27,0,10),Distal=(-46,0,0))
    for i in FING:
        b=N[i];rr=RR[par[i]].T@RR[i];sg=1 if b.startswith('Left') else -1
        if 'Thumb' in b: a=next(v for q,v in th.items() if q in b);L[i]=rr@eu('x',a[0]*k)@eu('y',sg*a[1]*k)@eu('z',sg*a[2]*k)
        else: a=next(v for q,v in CURL.items() if q in b);L[i]=rr@eu('x',-a*k)
    return L
def legs(G,P,tg,bend=7.,pw=None):
    """ankles to tg (dict side -> n,3): the knee keeps the captured plane, only bends; if the leg does not reach, the pelvis comes down. returns G,P"""
    G=G.copy();P=P.copy();a=np.linalg.norm(hd('LeftLowerLeg')-hd('LeftUpperLeg'));b=np.linalg.norm(hd('LeftFoot')-hd('LeftLowerLeg'));mx=np.sqrt(a*a+b*b+2*a*b*np.cos(np.radians(bend)))
    off={s:np.einsum('nij,j->ni',G[:,1]@RR[1].T,RH[I[F+'UpperLeg']]-RH[1]) for s,F in full.items()}
    for _ in range(6):
        z=np.zeros(len(G))
        for s in tg:
            d=tg[s]-P-off[s];h=np.linalg.norm(d[:,:2],axis=1);z=np.maximum(z,-(d[:,2]+np.sqrt(np.maximum(mx*mx-h*h,0)))*(1 if pw is None else pw[s]))      # how much the hip must come down
        if z.max()<1e-4: break
        P[:,2]-=np.maximum(gf(maximum_filter1d(np.maximum(z,0),17),5,mode='nearest'),0)
    for s,F in full.items():
        if s not in tg: continue
        u,l,f=I[F+'UpperLeg'],I[F+'LowerLeg'],I[F+'Foot'];hp=P+off[s];D=tg[s]-hp;L_=np.linalg.norm(D,axis=1);x1=mx if pw is None else mx*pw[s]+(a+b-1.5e-3)*(1-pw[s]);x0=.955*(a+b);L_=np.maximum(np.where(L_>x0,x0+(x1-x0)*np.tanh((L_-x0)/(x1-x0)),L_),.12);th=np.arccos(np.clip((L_**2-a*a-b*b)/(2*a*b),-1,1));x=G[:,u,:,0];y=G[:,u,:,1]
        Gl=eqrot(x,-th)@G[:,u]@(RR[u].T@RR[l])            # knee bend about the hinge of the thigh, from straight
        Gl[:,:,:]=np.stack([x,np.einsum('nij,nj->ni',eqrot(x,-th),y),np.cross(x,np.einsum('nij,nj->ni',eqrot(x,-th),y))],-1)
        v=y*a+Gl[:,:,1]*b;R_=arc(v,D);G[:,u]=R_@G[:,u];G[:,l]=R_@Gl
    return G,P
def eqrot(ax,an): return Ro.from_rotvec(ax*np.asarray(an)[:,None]).as_matrix()
def arc(a,b):
    a,b=unit(a),unit(b);c=np.cross(a,b);s=np.linalg.norm(c,axis=1);an=np.arctan2(s,(a*b).sum(1));return Ro.from_rotvec(c/np.maximum(s,1e-9)[:,None]*an[:,None]).as_matrix()
def kneeflex(G,F):
    u,l=I[F+'UpperLeg'],I[F+'LowerLeg'];return np.degrees(np.arccos(np.clip((G[:,u,:,1]*G[:,l,:,1]).sum(1),-1,1)))
BALL={s:hd(F+'Toes')-hd(F+'Foot') for s,F in full.items()}          # ankle -> ball of the foot at rest
def ball(G,H,s): return H[:,I[full[s]+'Toes']]
def skinv(G,H,idx):
    w=SW[idx];M=G@tr(RR);return np.einsum('pb,nbij,pbj->npi',w,M,V[idx][:,None]-RH[None],optimize=True)+np.einsum('pb,nbi->npi',w,H)
DOM=SW.argmax(1);SOLE={s:np.array([v for j in(I[F+'Foot'],I[F+'Toes']) for v in np.where(DOM==j)[0] if V[v,2]<.05]) for s,F in full.items()}
_s0=skinv
def skinv(G,H,idx): return _s0(G,H,idx) if len(idx)<600 else np.concatenate([_s0(G,H,idx[i:i+500]) for i in range(0,len(idx),500)],1)
