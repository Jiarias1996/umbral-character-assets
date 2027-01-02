"""base of the capsule clips (resigned, restless): captures from CR/src, feet on marks, arms by IK on anchors, skin contacts, closed loops.
Capsule parameters first: change them and rebuild."""
import sys,os,json;os.environ.setdefault("OMP_NUM_THREADS","1");os.environ.setdefault("OPENBLAS_NUM_THREADS","1");sys.path.insert(0,'/home/claude/scripts')
CAPR,CAPH=1.00,2.30            # inner radius, height (m)
GLASS_Y=-0.48                  # Root of the GLASS start point, facing -Y
import gp_lib
from src import Src as _S
CR='/home/claude/work/CR/'
def _src(p,heading=None):
    b=os.path.basename(p);q=CR+'src/'+b;return _S(q if os.path.exists(q) else p,heading=heading)
gp_lib.Src=_src
from pk_build import *
import gp_build as GB
GB.OUT=CR+'cmp/';GB.ST=CR+'src/'
OUT=CR+'cmp/'
for d in('cmp','ref','src','ver','dat'): os.makedirs(CR+d,exist_ok=True)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
E_=lambda n:np.tile(np.eye(3),(n,1,1))
ROOT0=lambda n:np.zeros((n,3))
fk=lambda G,P:FK(G,P,np.zeros((len(G),3)))
def ramp(n,a,b,c,d):
    """0 before a, 1 between b and c, 0 after d"""
    f=np.arange(n);return smooth5((f-a)/max(b-a,1e-6))*(1-smooth5((f-c)/max(d-c,1e-6)))
def key(n,*k): return curve([tuple(x) for x in k] if k[-1][0]>=n-1 else [tuple(x) for x in k]+[(n,k[-1][1])],n)
# ---------- capture ----------
_C={}
def cap(name,a,b,keys=None,stand=None,face=None,hz=10,mirror=False,T=None,**kw):
    """take a..b retargeted; keys [(clip frame, capture frame)] or T = time factor"""
    k=(name,a,b,stand,face,hz,mirror,str(kw))
    if k not in _C: _C[k]=take(name,a,b,stand or(a,b),face=a if face is None else face,mirror=mirror,hz=hz,**kw)
    t=_C[k];keys=keys or [(0,a),(int(round((b-a-2)*(T or 1))),b-2)];m=warp(t,[(c,x-a) for c,x in keys]);m['G']=rollsmooth(m['G']);m['P']=m['P'].copy();return m
LEGB=[i for i,b in enumerate(N) if any(k in b for k in('Leg','Foot','Toes','Knee'))];UPB=[i for i in range(len(N)) if i not in LEGB and i>1]
def armb(F): return [i for i,b in enumerate(N) if b.startswith(F) and any(k in b for k in('Shoulder','UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little'))]
def upper(G,Gs,w,bones=None):
    """the upper body of a capture (locals) on another body"""
    L=LOC(G);Ls=LOC(Gs);w=np.broadcast_to(np.asarray(w,float),(len(G),))
    for i in(UPB if bones is None else bones): L[:,i]=sl(L[:,i],Ls[:,i],w)
    return GLO(L)
def delta(G,Gs,w=1.,bones=('Spine','Chest','UpperChest','Neck','Head','LeftShoulder','RightShoulder'),hp=None,ref=None,cyc=False):
    """adds the captured small movement (around its own mean, or what is faster than hp frames) of some bones"""
    L=LOC(G);Ls=LOC(Gs);n=len(G);w=np.broadcast_to(np.asarray(w,float),(n,))
    for b in bones:
        i=I[b];x=Ls[:,i];m=Ro.from_matrix(x).mean().as_matrix() if ref is None else x[ref];d=Ro.from_matrix(m.T@x).as_rotvec()
        if hp: d=d-gf(d,hp,axis=0,mode='nearest')
        L[:,i]=L[:,i]@Ro.from_rotvec(d*w[:,None]).as_matrix()
    return GLO(L)
def cycle(m,L,K):
    """loop of L frames: the last K frames go into what came before the first. m must start K frames before the loop. returns G,P with L+1 frames, last = first"""
    Lc=LOC(m['G']);P=m['P'];x=np.arange(L)+K;w=smooth5((np.arange(L)-(L-K))/K);pre=np.clip(x-L,0,None);Lo=Lc[x].copy();Po=P[x].copy();k=np.where(w>0)[0]
    for i in k: Lo[i]=sl(Lc[x[i]],Lc[pre[i]],np.full(len(N),w[i]))
    off=(P[x[-1]+1]-P[K]) if x[-1]+1<len(P) else P[x[-1]]-P[K-1];Po[k]=P[x[k]]*(1-w[k])[:,None]+(P[pre[k]]+off)*w[k][:,None]
    G=GLO(Lo);return np.r_[G,G[:1]],np.r_[Po,Po[:1]+off],off
# ---------- feet ----------
def plants(G,P,v=.22,zt=.022,mn=9,gap=7,vz=.25,root=None):
    """where the ball of each foot is still, from the motion itself: side -> [(f0,f1,xy,yaw None)]"""
    H=fk(G,P);o={};zz=gf(np.minimum(H[:,I['LeftToes'],2],H[:,I['RightToes'],2]),6,mode='nearest')
    for s,F in full.items():
        b=gf(H[:,I[F+'Toes']],2,axis=0,mode='nearest');sp=np.linalg.norm(np.gradient(b[:,:2],axis=0),axis=1)*120;c=(sp<v)&(b[:,2]<zz+zt+.008);iv=[];f=0;n=len(c)
        while f<n:
            if c[f]:
                g=f
                while g+1<n and c[g+1]: g+=1
                if iv and f-iv[-1][1]<=gap: iv[-1][1]=g
                else: iv.append([f,g])
                f=g
            f+=1
        o[s]=[(a,g,H[a:g+1,I[F+'Toes'],:2].mean(0),None) for a,g in iv if g-a>=mn or a==0 or g==n-1]
    return o
HOME=IB;HYAW=IY       # footprints and foot yaws of Idle
FREE=0.;TOEUP=-1;LIFT=.024
def feet(G,P,plants,rot=None):
    """feet on their marks. plants: side -> [(f0,f1,ball xy,yaw)]; between two marks the captured path is kept, shifted from one mark to the other. returns G with the feet, ankle targets, planted weight"""
    G=G.copy();n=len(G);f=np.arange(n);H=FK(G,P,np.zeros((n,3)));tg={};pw={}
    for s,F in full.items():
        i,j=I[F+'Foot'],I[F+'Toes'];bc=H[:,j].copy();R=G[:,i]@RR[i].T;ya=np.unwrap(yawof(G[:,i],F));iv=plants[s];off=np.zeros((n,3));yo=np.zeros(n);pl=np.zeros(n)
        mk=[(a,b,np.r_[xy,Z_B],yw) for a,b,xy,yw in iv]
        for a,b,p,yw in mk: q=slice(max(a,0),min(b,n-1)+1);off[q]=p-bc[q];yo[q]=(yw-ya[q]+np.pi)%(2*np.pi)-np.pi if yw is not None else 0;pl[q]=1
        # before the first print and after the last one the foot goes back to the captured path without a jump
        a0,bz=max(mk[0][0],0),min(mk[-1][1],n-1)
        if a0>0: u=smooth5(f[:a0]/a0);off[:a0]=off[a0]*u[:,None];yo[:a0]=yo[a0]*u
        if bz<n-1: u=1-smooth5((f[bz+1:]-bz)/(n-1-bz));off[bz+1:]=off[bz]*u[:,None];yo[bz+1:]=yo[bz]*u
        # a small pivot of the planted foot stays: the captured turn about the ball, without drift
        for (a0,b0,p0,_),(a1,b1,p1,_2) in zip(mk,mk[1:]):
            u=(f[b0:a1+1]-b0)/(a1-b0);w0=1-smooth5(u/.5);w1=smooth5((u-.5)/.5);m0=(off[b0]+off[a1])/2*FREE;ym=(yo[b0]+yo[a1])/2*FREE;mid=1-w0-w1;off[b0:a1+1]=off[b0]*w0[:,None]+off[a1]*w1[:,None]+m0*mid[:,None];yo[b0:a1+1]=yo[b0]*w0+yo[a1]*w1+ym*mid
        ball=bc+off;Y=Rz(ya);T=tr(Y)@R;rv=Ro.from_matrix(T).as_rotvec();m=np.degrees(np.linalg.norm(rv,axis=1));k=smooth5((m-3)/8);pls=gf(pl,2.5,mode='nearest');g=pls*k+(1-pls)
        rp=rv.copy();rp[:,0]=np.where(rv[:,0]<0,rv[:,0]*(1-pls),rv[:,0]) if TOEUP<0 else np.where(rv[:,0]>0,rv[:,0]*(1-pls),rv[:,0]);rp[:,1:]*=(1-.75*pls)[:,None];T=Ro.from_rotvec(rp*g[:,None]).as_matrix()
        piv=gf(ya+yo,2,mode='nearest')
        if rot and s in rot: piv=piv+np.radians(curve(rot[s],n))
        ex=np.radians(curve(rot[s],n)) if rot and s in rot else 0*ya
        D=sl(Rz(gf(yo,2,mode='nearest')+ex)@R,Rz(piv)@T,pls);G[:,i]=D@RR[i];flat=Rz(piv);G[:,j]=sl(D@RR[j],flat@RR[j],pls);tg[s]=ball-np.einsum('nij,j->ni',D,BALL[s]);pw[s]=pls
    return G,tg,pw
def floorfix(G,P,tg,pw,it=4,clear=None):
    """like the one of pk_build, but the sole of the foot that travels stays above `clear`"""
    tg={k:v.copy() for k,v in tg.items()}
    for k in range(it):
        G1,P1=legs(G,P,tg,pw=pw);H=fk(G1,P1)
        for s in tg: c=.001+(0 if clear is None else clear[s]);z=skinv(G1,H,SOLE[s])[...,2].min(1);e=np.where(z<c,c-z,0)*(1-pw[s])+pw[s]*(.001-z);tg[s][:,2]+=gf(e,1.,mode='nearest') if k<it-1 else e
    return legs(G,P,tg,pw=pw)+(tg,)
def clearance(tg,pl,n):
    """the foot that travels clears the floor"""
    f=np.arange(n);CL={};o={}
    for s in tg:
        z=sorted(pl[s],key=lambda q:q[0]);o[s]=tg[s].copy();CL[s]=np.zeros(n)
        for q0,q1 in zip(z,z[1:]):
            a,b=q0[1],q1[0]
            if b-a>6: u=np.clip((f-a)/(b-a),0,1);v=LIFT*min(1,(b-a)/34.)*np.sin(np.pi*u)**1.2;o[s][:,2]+=v*.6;CL[s]+=v*.75
    return o,CL
def plantfeet(G,P,pl,rot=None,free=0.,it=4,up=-1,stay=True):
    G,tg,pw=feet(G,P,pl,rot);tg,CL=clearance(tg,pl,len(G))
    G1,P1,t1=floorfix(G,P,tg,pw,it,CL)
    if stay:        # never both soles in the air: the lower one comes down to the floor
        for _ in range(3):
            H=fk(G1,P1);z={s:skinv(G1,H,SOLE[s])[...,2].min(1) for s in'LR'};m=np.minimum(z['L'],z['R']);e=gf(np.maximum(m-.0015,0),2.5,mode='nearest')
            if m.max()<.004: break
            for s in'LR': tg[s]=tg[s].copy();tg[s][:,2]-=e*np.exp(-(z[s]-m)/.02)*(1-pw[s])
            G1,P1,t1=floorfix(G,P,tg,pw,it,CL)
    return G1,P1,t1,pw
def periodic(pl,M,L,off=(0,0),yoff=0.):
    """prints of a closed walk: every print measured once, whole, and repeated before and after the loop"""
    o={}
    for s in pl:
        k=[q for q in pl[s] if M<=(q[0]+q[1])/2<M+L];z=[]
        for c in(-1,0,1):
            for a,b,xy,y in k: z.append((a+c*L,b+c*L,np.asarray(xy)+c*np.asarray(off,float),None if y is None else y+c*yoff))
        o[s]=[q for q in z if q[1]>=0 and q[0]<2*M+L+1]
    return o
def widen(G,P,pl,w=.10,keep=()):
    """the prints do not come closer than w to the line of the pelvis: her thighs need the room"""
    y=hipyaw(G);n=len(P)
    for s in pl:
        sg=1 if s=='L' else -1;z=[]
        for j,(a,b,xy,yw) in enumerate(pl[s]):
            k=np.clip((a+b)//2,0,n-1);l=np.array([np.cos(y[k]),np.sin(y[k])]);d=sg*((np.asarray(xy)-P[k,:2])@l)
            if d<w and (s,j) not in keep: xy=np.asarray(xy)+sg*l*(w-d)*.9
            z.append((a,b,xy,yw))
        pl[s]=z
    return pl
def seal(G,P,k=50):
    """closes what is left between the last frame and the first one, spread over the last k frames"""
    L=LOC(G);n=len(G);d=Ro.from_matrix(tr(L[-1])@L[0]).as_rotvec();w=smooth5((np.arange(n)-(n-1-k))/k);print('  cierre: resto grados',round(float(np.degrees(np.linalg.norm(d,axis=1)).max()),2),'mm',round(float(abs(P[-1,2]-P[0,2])*1000),2));L=L@Ro.from_rotvec((w[:,None,None]*d[None]).reshape(-1,3)).as_matrix().reshape(L.shape);P=P.copy();P[:,2]+=w*(P[0,2]-P[-1,2]);G=GLO(L);G[-1]=G[0];return G,P
def kneesout(G,a):
    a=np.broadcast_to(np.asarray(a,float),(len(G),))
    for F,sg in(('Left',1),('Right',-1)): G=turn(G,F+'UpperLeg',Rz(np.radians(sg*a)))
    return G
def level(G,P,slow=20,z=None):
    """height of the whole: the lower ball of the foot at its rest height"""
    b=balls(G,P);q=np.minimum(b['L'][:,2],b['R'][:,2]);P=P.copy();P[:,2]+=Z_B-gf(q,slow,mode='nearest');return P
# ---------- arms ----------
def al(a,b): return arc(a,b)
HANDC={F:hd(F+'Hand')+np.array([(1 if F=='Left' else -1)*.075,-.004,-.022]) for F in full.values()}       # middle of the palm at rest
def world(G,H,b,x):
    """points given on the rest mesh, carried by bone b (None: world)"""
    x=np.asarray(x,float)
    if b is None: return np.broadcast_to(x,(len(G),3)).copy()
    i=I[b];return H[:,i]+np.einsum('nij,...j->ni',G[:,i]@RR[i].T,np.broadcast_to(x,(len(G),3))[0]-RH[i]) if x.ndim==1 else H[:,i]+np.einsum('nij,nj->ni',G[:,i]@RR[i].T,x-RH[i])
def wdir(G,b,d):
    d=np.broadcast_to(np.asarray(d,float),(len(G),3));d=d if b is None else np.einsum('nij,nj->ni',G[:,I[b]]@RR[I[b]].T,d);return unit(d)
def handrot(F,f,p):
    """global rotation of the hand with the fingers along f and the palm facing p"""
    sg=1 if F=='Left' else -1;p=unit(p-(p*f).sum(-1,keepdims=True)*f);A=np.stack([f,p,np.cross(f,p)],-1);f0=np.array([sg,0,0.]);p0=np.array([0,0,-1.]);B=np.stack([f0,p0,np.cross(f0,p0)],-1);return A@B.T@RR[I[F+'Hand']]
def armik(G,P,F,T,w=1.,Rh=None,el=None,wr=None):
    """wrist of arm F to T (n,3) with weight w, hand to rotation Rh, elbow towards the direction el (world, n,3; None keeps its side)"""
    G=G.copy();n=len(G);H=fk(G,P);u_,l_,h_=I[F+'UpperArm'],I[F+'LowerArm'],I[F+'Hand'];w=np.broadcast_to(np.asarray(w,float),(n,));wr=w if wr is None else np.broadcast_to(wr,(n,));L=LOC(G);S,E,Wr=H[:,u_],H[:,l_],H[:,h_];a=np.linalg.norm(E-S,axis=1);b=np.linalg.norm(Wr-E,axis=1)
    T=Wr*(1-w)[:,None]+T*w[:,None];D=T-S;d=np.linalg.norm(D,axis=1);e=D/d[:,None];m=np.clip(d,.14,(a+b)*.992);T=S+e*m[:,None];k0=E-S;k0=k0-(k0*e).sum(1)[:,None]*e;k0=k0/np.maximum(np.linalg.norm(k0,axis=1),1e-6)[:,None]
    if el is not None:
        k1=el-(el*e).sum(1)[:,None]*e;k1=unit(k1);an=np.arctan2((np.cross(k0,k1)*e).sum(1),(k0*k1).sum(1));an=np.unwrap(an)*w;k0=np.einsum('nij,nj->ni',eqrot(e,an),k0)
    x=(a*a-b*b+m*m)/(2*m);E2=S+e*x[:,None]+k0*np.sqrt(np.maximum(a*a-x*x,0))[:,None]
    Ru=al(E-S,E2-S);Gu=Ru@G[:,u_];Gf=Ru@G[:,l_];Rf=al(np.einsum('nij,nj->ni',Ru,Wr-E),T-E2);Gf=Rf@Gf
    # the elbow is a hinge: the humerus turns about its own axis so that the forearm bends about its x
    y,f,xx=Gu[:,:,1],Gf[:,:,1],Gu[:,:,0];c=np.cross(y,f);s_=np.linalg.norm(c,axis=1);c=c/np.maximum(s_,1e-6)[:,None];q=np.arctan2((np.cross(xx,c)*y).sum(1),(xx*c).sum(1))*smooth5((np.degrees(np.arcsin(np.clip(s_,0,1)))-8)/14)*w;Gu=eqrot(y,q)@Gu
    xl=Gf[:,:,0];cp=c-(c*f).sum(1)[:,None]*f;q=np.arctan2((np.cross(xl,cp)*f).sum(1),(xl*cp).sum(1))*smooth5((np.degrees(np.arcsin(np.clip(s_,0,1)))-8)/14)*w;hold=G[:,h_].copy();Gf=eqrot(f,q)@Gf
    Gh=Rf@Ru@hold
    if Rh is not None:
        Gh=sl(Gh,Rh,wr)
        # the forearm does not roll more than a person's: the rest of the turn of the hand is given up
        r0=RR[l_].T@RR[h_];q=Ro.from_matrix(tr(Gf)@Gh@r0.T).as_quat();tw=2*np.arctan2(q[:,1],q[:,3]);tw=(tw+np.pi)%(2*np.pi)-np.pi;tw=np.unwrap(tw);tw-=2*np.pi*np.round(np.median(tw)/(2*np.pi));L_=np.radians(105);t2=np.where(np.abs(tw)>L_-.35,np.sign(tw)*(L_-.35+.35*np.tanh((np.abs(tw)-L_+.35)/.35)),tw);ax=np.einsum('nij,j->ni',Gf,np.array([0,1.,0]));Gh=eqrot(ax,t2-tw)@Gh
    L=LOC(G);p=par[u_];L[:,u_]=tr(G[:,p])@Gu;L[:,l_]=tr(Gu)@Gf;L[:,h_]=tr(Gf)@Gh;return helpers2(GLO(L))
def helpers2(G): L=LOC(G);return helpers(G,L)          # keeps the fingers that are there
def wristfor(F,C,Rh):
    """wrist so that the middle of the palm is at C"""
    return C-np.einsum('nij,j->ni',Rh@RR[I[F+'Hand']].T,HANDC[F]-RH[I[F+'Hand']])
def reach(G,P,F,w,at,pos,fing,palm,el=None,elb='UpperChest',wr=None,wrist=False):
    """hand F on a point of bone `at` (rest-mesh coordinates; None: world) with fingers / palm directions in the same axes; el elbow direction in chest axes"""
    H=fk(G,P);Rh=handrot(F,wdir(G,at,fing),wdir(G,at,palm));C=world(G,H,at,pos);T=C if wrist else wristfor(F,C,Rh);return armik(G,P,F,T,w,Rh,None if el is None else wdir(G,elb,el),wr)
# ---------- surfaces ----------
TRI=rig['tri'];_ix=lambda f:[i for i,b in enumerate(N) if f(b)]
HANDV={F:np.where(SW[:,_ix(lambda b:b.startswith(F) and any(k in b for k in('Hand','Thumb','Index','Middle','Ring','Little')))].sum(1)>.95)[0] for F in full.values()}
FOREV={F:np.where(SW[:,_ix(lambda b:b.startswith(F) and 'LowerArm' in b)].sum(1)>.95)[0][::2] for F in full.values()}
_arm=lambda F:(lambda b:b.startswith(F) and any(k in b for k in('UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little')))
def _surf(f): t=TRI[(SW[:,_ix(f)].sum(1)>.8)[TRI].all(1)];v=np.unique(t);r=np.full(len(V),-1);r[v]=np.arange(len(v));return v,[tuple(x) for x in r[t]]
SURF=dict(head=_surf(lambda b:b in('Head','Neck')),trunk=_surf(lambda b:b in('Hips','Spine','Chest','UpperChest','Neck') or 'Shoulder' in b),legs=_surf(lambda b:any(k in b for k in('Leg','Knee','Foot','Toes'))),legL=_surf(lambda b:b.startswith('Left') and any(k in b for k in('Leg','Knee','Foot','Toes'))),legR=_surf(lambda b:b.startswith('Right') and any(k in b for k in('Leg','Knee','Foot','Toes'))),armL=_surf(_arm('Left')),armR=_surf(_arm('Right')))
def _noPony(x):
    v,T=x;k=(V[v,1]<hd('Head')[1]+.085)&(V[v,2]>1.47);r=np.full(len(v),-1);r[k]=np.arange(k.sum());t=r[np.array(T)];return v[k],[tuple(a) for a in t[(t>=0).all(1)]]
HEADS=_noPony(SURF['head'])
def sdepth(G,P,F,f,surf,part,caps=None):
    """signed depth of the part in the surface (+ inside, m) and the outward direction"""
    g=G[f:f+1];h=fk(g,P[f:f+1]);vs=dict(arm=ARMALL[F],hand=HANDV[F][::2],fore=FOREV[F],both=np.r_[HANDV[F][::3],FOREV[F][::2]])[part];Y=skinv(g,h,vs)[0]
    if surf=='floor': d=-Y[:,2];i=d.argmax();return d[i],np.array([0,0,1.]),Y[i]
    if surf=='glass':
        c=np.radians(caps[2]);R=np.array([[np.cos(c),-np.sin(c)],[np.sin(c),np.cos(c)]]);X=Y[:,:2]@R.T+caps[:2];r=np.linalg.norm(X,axis=1);i=(r-CAPR).argmax();nn=-(X[i]/r[i])@R;return r[i]-CAPR,np.r_[nn,0],Y[i]
    if surf=='head':      # the head has several shells: the outer one is found from outside, towards the middle of the skull
        v,T=HEADS;S=skinv(g,h,v)[0];t=BVHTree.FromPolygons([tuple(p) for p in S],T);k=I['Head'];c=h[0,k]+g[0,k]@RR[k].T@np.array([0,-.03,.095]);D_=Y-c;r=np.linalg.norm(D_,axis=1);U=D_/r[:,None];de=np.full(len(Y),-.3)
        for i in np.where(r<.34)[0]:
            q=t.ray_cast(Vector(c+U[i]*.5),Vector(-U[i]),.5)
            if q[0] is not None: de[i]=.5-q[3]-r[i]
        if de.max()<=-.29: return -.2,-unit(Y.mean(0)-c)*-1,Y[0]
        m=de.max();k=de>m-.006;return m,unit(U[k].mean(0)),Y[de.argmax()]
    v,T=SURF[surf];S=skinv(g,h,v)[0];t=BVHTree.FromPolygons([tuple(p) for p in S],T);best=(-9,None,None);al_=[]
    for p in Y:
        l,nn,_,d=t.find_nearest(Vector(p),.25)
        if l is None: continue
        q=Vector(p)-l;ins=q.dot(nn)<0
        if ins and d>.012 and not PC.inside(t,p): ins=False
        s=d if ins else -d
        al_.append((s,np.array(-q/d if ins else q/d) if d>1e-5 else np.array(nn),p))
    if not al_: return best
    m=max(a[0] for a in al_);nn=np.sum([a[1] for a in al_ if a[0]>m-.005],0);b=max(al_,key=lambda a:a[0]);return m,(nn/np.linalg.norm(nn) if np.linalg.norm(nn)>.3 else b[1]),b[2]
def press(G,P,F,w,surf,part='hand',gap=.0015,it=4,step=4,sig=1.3,caps=None,cyc=False,mx=.09,verb=True,el=None,only=None):
    """where w>0 the part is carried to the surface: neither inside nor floating. Returns G and the remaining depth (mm) where w=1"""
    n=len(G);fr=np.unique(np.r_[np.arange(0,n,step),n-1]);rep=[]
    for k in range(it+1):
        e=np.zeros((len(fr),3));r=[]
        for j,f in enumerate(fr):
            if w[f]<.01: continue
            d,nn,_=sdepth(G,P,F,f,surf,part,caps)
            if nn is None: continue
            if w[f]>.98: r.append(d*1000)
            mv=(d+gap) if d+gap>0 else (d+gap)*w[f];e[j]=nn*np.clip(mv,-mx,mx)*(1. if k==0 else .8)
        rep.append((round(min(r),1),round(max(r),1)) if r else None)
        if k==it: break
        if cyc: m_=len(e)-1;z=np.concatenate([e[:-1]]*3);e=np.vstack([gf(z,sig,axis=0)[m_:2*m_],gf(z,sig,axis=0)[m_:m_+1]])
        else: e=gf(e,sig,axis=0,mode='nearest')
        Y=e.copy() if n==1 else np.stack([PchipInterpolator(fr,e[:,a])(np.arange(n)) for a in range(3)],1);H=fk(G,P);G=armik(G,P,F,H[:,I[F+'Hand']]+Y,1.,G[:,I[F+'Hand']])
    if verb: print('   apoyo',F,surf,part,'mm',rep[0],'->',rep[-1]);
    return G
def stack(G,P,over,under,w,gap=.002,it=5,step=4,sig=1.5,d=(0,0,1.),cyc=False,cell=.012):
    """forearm and hand `over` (Left/Right) lie on top of the arm `under` along direction d: cells seen along d"""
    n=len(G);fr=np.unique(np.r_[np.arange(0,n,step),n-1]);d=unit(np.array(d,float));a=unit(np.cross(d,[.3,1,.1]));b=np.cross(d,a);vo=np.r_[HANDV[over],FOREV[over]];vu=np.where(SW[:,_ix(_arm(under))].sum(1)>.8)[0];rep=[]
    for k in range(it+1):
        e=np.zeros(len(fr));r=[]
        for j,f in enumerate(fr):
            if w[f]<.01: continue
            h=fk(G[f:f+1],P[f:f+1]);A=skinv(G[f:f+1],h,vo)[0];B_=skinv(G[f:f+1],h,vu)[0];ca=np.round(np.c_[A@a,A@b]/cell).astype(int);cb=np.round(np.c_[B_@a,B_@b]/cell).astype(int);top={}
            for c,z in zip(map(tuple,cb),B_@d): top[c]=max(top.get(c,-9),z)
            x=[top[c]-z for c,z in zip(map(tuple,ca),A@d) if c in top]
            if len(x)<4: continue
            x=np.sort(x)[-4:].mean()
            if w[f]>.98: r.append(x*1000)
            e[j]=(x+gap) if x+gap>0 else (x+gap)*w[f]
        rep.append((round(min(r)),round(max(r))) if r else None)
        if k==it: break
        e=gf(np.clip(e,-.05,.08),sig,mode='nearest')*.9;Y=PchipInterpolator(fr,e)(np.arange(n))[:,None]*d;H=fk(G,P);G=armik(G,P,over,H[:,I[over+'Hand']]+Y*w[:,None],1.,G[:,I[over+'Hand']])
    print('   apila',over,'sobre',under,rep[0],'->',rep[-1]);return G
# ---------- fingers ----------
def curls(n,L=((0,.0),),R=((0,.0),),seed=0,amp=.05,cyc=False,lag=3):
    """finger locals: curl 0 relaxed hand of Idle, 1 fist, negative open; every finger with its own small drift and delay"""
    rg=np.random.default_rng(seed);out=np.repeat(IL[None],n,0)
    for s,ks in(('Left',L),('Right',R)):
        k=key(n,*ks) if np.ndim(ks)==2 or isinstance(ks[0],tuple) else np.asarray(ks)
        for j,g in enumerate(('Thumb','Index','Middle','Ring','Little')):
            t=np.arange(n)/max(n-1,1);d=sum(rg.normal()*np.sin(2*np.pi*(h*t+rg.random()))/h**.5 for h in range(1,2+max(1,n//160)))*amp*.6
            if not cyc: d=d*np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/20)
            c=np.roll(k,0);c=np.interp(np.arange(n)-lag*j,np.arange(n),k) if not cyc else k;c=c+d
            for i in FING:
                if N[i].startswith(s) and g in N[i]: a=sl(np.broadcast_to(IL[i],(n,3,3)).copy(),np.broadcast_to(FIST[i],(n,3,3)).copy(),np.clip(c,0,1));b=sl(a,np.broadcast_to(GB.FLAT[i],(n,3,3)).copy(),np.clip(-c,0,1));out[:,i]=b
    return out
def setf(G,fg): return helpersf(G,fg)
# ---------- ends and saving ----------
def ends(G,P,A,B,k0=14,k1=14):
    return pin(G,P,A,B,k0,k1)
SIG={}
def put(nm,G,P,root=None,cap0=(0,0,0),cont=(),cyc=False,**x):
    """saves the clip; cont: [(f0,f1,part,surface)] contacts to check"""
    if cyc: G=G.copy();P=P.copy();G[-1]=G[0];P[-1,2]=P[0,2]
    root=np.zeros((len(G),3)) if root is None else root;save(OUT+nm+'.npz',G,P,root,cap0=np.array(cap0,float),contactos=json.dumps([list(c) for c in cont]),**x);print('OK',nm,round((len(G)-1)/120,2),'s',flush=True)
def load(nm): d=np.load(OUT+nm+'.npz');return d['G'].astype(float),d['H'][:,1].astype(float),d
def pose(nm,k=0): G,P,_=load(nm);return G[k],P[k]
def posesave(nm,G,P): np.savez(CR+'src/'+nm+'.npz',G=G,P=P)
def poseload(nm): d=np.load(CR+'src/'+nm+'.npz');return d['G'],d['P']
def unclip(G,P,lock=1,rounds=5,step=5): G,H=PC.unclip(G.copy(),fk(G,P),rounds=rounds,lock=-1,verb=False,step=step);return helpers2(G)     # the ends are joined afterwards by pin, with a longer fade
def slc(A,B,w):
    """slerp per frame without changing side when the two rotations are almost opposite"""
    v=Ro.from_matrix(tr(A)@B).as_rotvec();a=np.linalg.norm(v,axis=1);u=v/np.maximum(a,1e-9)[:,None];c=np.stack([v,u*(a-2*np.pi)[:,None]]);o=np.empty_like(v);m=int(np.argmin(a));o[m]=v[m]
    for r in(range(m+1,len(v)),range(m-1,-1,-1)):
        for i in r: q=o[i-1] if i>m else o[i+1];d=np.linalg.norm(c[:,i]-q,axis=1);o[i]=c[d.argmin(),i]
    return A@Ro.from_rotvec(o*np.broadcast_to(w,(len(v),))[:,None]).as_matrix()
def lowz(G,P,bones): i=np.where(SW[:,[I[b] for b in bones]].sum(1)>.6)[0][::3] if 'Hips' not in bones else np.where(SW[:,[I[b] for b in('Hips','Spine','LeftUpperLeg','RightUpperLeg','LeftKneeHelper','RightKneeHelper')]].sum(1)>.5)[0][::2];return skinv(G,fk(G,P),i)[...,2].min(1)

# ---------- standing and travelling bodies ----------
def hipyaw(G): M=G[:,1]@RR[1].T;return np.unwrap(np.arctan2(M[:,1,0],M[:,0,0]))
def rigid(G,P,a=0.,d=(0,0),about=None):
    """whole body turned a degrees (about a point) and moved"""
    R_=Rz(np.array([np.radians(a)]))[0];c=np.r_[about if about is not None else (0,0),0.];return np.einsum('ab,nibc->niac',R_,G),(P-c)@R_.T+c+np.r_[d,0.]
def slump(G,k,ks=None):
    """defeated carriage: trunk, neck and head sink, shoulders forward. k scalar or per frame"""
    n=len(G);k=np.broadcast_to(np.asarray(k,float),(n,))
    for b,a in(('Spine',2.5),('Chest',4.5),('UpperChest',4.5),('Neck',9.),('Head',10.)): G=turn(G,b,eqrot(lateral(G),a*k*np.pi/180))
    for F,sg in(('Left',1),('Right',-1)): u=G[:,I['UpperChest']]@RR[I['UpperChest']].T;G=turn(G,F+'Shoulder',u@eu('z',-sg*7.*k)@eu('y',sg*5.*k)@tr(u))
    return G
def lateral(G): y=hipyaw(G);return np.stack([np.cos(y),np.sin(y),0*y],-1)
def sole(G,P,F): return lowz(G,P,[F+'Foot',F+'Toes'])
def standfeet(G,P,pl,rot=None,free=0.,up=-1):
    G,P,tg,pw=plantfeet(G,P,pl,rot,free,up=up);return G,P
def homemarks(n): return {s:[(0,n,HOME[s],HYAW[s])] for s in'LR'}
def overfeet(P,G,f0=0,f1=6,to=None):
    """moves the capture so that its feet, at frames f0..f1, are around the footprints of Idle"""
    b=balls(G,P);c=np.mean([b[s][f0:f1,:2].mean(0) for s in'LR'],0);t=np.mean([HOME[s] for s in'LR'],0) if to is None else to;P=P.copy();P[:,:2]+=t-c;return P
class Path:
    """plan curve by its curvature: k(s) given as [(s, 1/m)], from the origin heading -Y"""
    def __init__(s,ks,smax,at=(0,0),a0=0.,ds=.002):
        s.s=np.arange(-1.5,smax+1.5,ds);x,k=zip(*ks);kk=np.interp(s.s,x,k) if len(ks)<2 else PchipInterpolator(x,k,extrapolate=False)(np.clip(s.s,x[0],x[-1]));i0=np.searchsorted(s.s,0);a=np.cumsum(kk)*ds;a=a-a[i0]+np.radians(a0);t=np.stack([np.sin(a),-np.cos(a)],1);p=np.cumsum(t,0)*ds;s.a=a;s.p=p-p[i0]+np.array(at,float)
    def psi(s,x): return np.interp(x,s.s,s.a)
    def at(s,x): return np.stack([np.interp(x,s.s,s.p[:,i]) for i in(0,1)],-1)
    def map(s,xy):
        """straight walk coordinates (x lateral, -y along) -> plan"""
        u=-xy[...,1];a=s.psi(u);return s.at(u)+xy[...,0,None]*np.stack([np.cos(a),np.sin(a)],-1)
def bend(G,P,path,pl,sc=1.,lag=8,lead=(0,0),toe=0.):
    """a straight walk (towards -Y) laid on a plan curve: the pelvis and every footprint by their own place on it; the trunk leads the turn. returns G,P,plants"""
    X=P[:,:2]*[1,sc];a=gf(path.psi(-X[:,1]),lag,mode='nearest');R_=Rz(a);G=R_[:,None]@G;Q=P.copy();Q[:,:2]=path.map(X);o={}
    for s,F in full.items():
        o[s]=[]
        for f0,f1,xy,yw in pl[s]: z=np.asarray(xy)*[1,sc];o[s].append((f0,f1,path.map(z),float(yw+path.psi(-z[1])) if yw is not None else None))
    return G,Q,o
def withyaw(G,pl):
    """captured yaw of every planted foot"""
    for s,F in full.items():
        ya=np.unwrap(yawof(G[:,I[F+'Foot']],F));pl[s]=[(a,b,xy,float(ya[max(a,0):b+1].mean()) if yw is None else yw) for a,b,xy,yw in pl[s]]
    return pl
def leadturn(G,k,chest=5.,head=14.):
    """the head and the chest go first into the turn. k per frame, + = to her left"""
    n=len(G);k=np.broadcast_to(np.asarray(k,float),(n,))
    for b,a in(('Chest',chest*.5),('UpperChest',chest*.5),('Neck',head*.45),('Head',head*.55)): G=turn(G,b,Rz(np.radians(a*k)))
    return G
def smoothroot(P,o0,o1,sig=22): return rootpath(P,np.r_[np.asarray(o0,float)[:2],0],np.r_[np.asarray(o1,float)[:2],0],sig)

def armsout(G,a):
    """the arms hang a little away from her hips, wider than those of the actor"""
    y=hipyaw(G);fw=np.stack([np.sin(y),-np.cos(y),0*y],-1);a=np.broadcast_to(np.asarray(a,float),(len(G),))
    for F,sg in(('Left',1),('Right',-1)): G=turn(G,F+'UpperArm',eqrot(fw,np.radians(sg*a)))
    return G

def jointo(G,P,F,w,t):
    """from the arm that is there to the target t=(wrist, hand, elbow direction), in the joints"""
    L=LOC(G);Lt=LOC(armik(G,P,F,t[0],1.,t[1],t[2]))
    for b in('UpperArm','LowerArm','Hand'): i=I[F+b];L[:,i]=slc(L[:,i],Lt[:,i],w)
    return helpers2(GLO(L))
ARMALL={F:np.where(SW[:,_ix(_arm(F))].sum(1)>.9)[0][::4] for F in full.values()}
def elbowclear(G,P,F,caps,step=4,lim=70):
    """the elbow goes around the line shoulder - hand, just enough not to cross the glass"""
    n=len(G);fr=np.unique(np.r_[np.arange(0,n,step),n-1]);H=fk(G,P);ph=np.zeros(len(fr));ids=[i for i,b in enumerate(N) if b.startswith(F) and any(k in b for k in('UpperArm','LowerArm','Elbow'))];u=I[F+'UpperArm'];h_=I[F+'Hand']
    def rot(g,f,a): e=unit(H[f,h_]-H[f,u]);R_=Ro.from_rotvec(e*a).as_matrix();q=g.copy();q[0,ids]=R_@q[0,ids];return q
    for j,f in enumerate(fr):
        for a in sorted(np.arange(-lim,lim+1,7),key=abs):
            g=rot(G[f:f+1],f,np.radians(a));d=glassd(g,P[f:f+1],ARMALL[F],caps)
            if d<-.003: ph[j]=a;break
        else: ph[j]=ph[j-1]
    from scipy.ndimage import maximum_filter1d
    s_=np.sign(ph.sum() or 1);m=maximum_filter1d(np.maximum(ph*s_,0),7);a=np.radians(PchipInterpolator(fr,gf(m,2))(np.arange(n)))*s_;print('   codo',F,'gira grados max',round(float(np.degrees(np.abs(a)).max())));e=unit(H[:,h_]-H[:,u]);R_=eqrot(e,a);G=G.copy();hold=G[:,h_].copy();L=LOC(G)
    for i in ids: G[:,i]=R_@G[:,i]
    G2=LOC(G);G2[:,h_]=tr(G[:,I[F+'LowerArm']])@hold
    for i in FING:
        if N[i].startswith(F): G2[:,i]=L[:,i]
    return helpers2(GLO(G2))
def glassd(g,p,vs,caps): return float((np.linalg.norm(skinv(g,fk(g,p),vs)[0,:,:2]+np.array(caps[:2]),axis=1)-CAPR).max())

def carry(pl,P0,P1,dy=None):
    """prints found on a journey, taken to the same journey moved: they keep their place under the body at the middle of the support. dy: extra heading per frame"""
    o={};n=len(P0)
    for s in pl:
        o[s]=[]
        for a,b,xy,yw in pl[s]:
            k=int(np.clip((max(a,0)+min(b,n-1))//2,0,n-1));d=0. if dy is None else float(dy[k]);R_=np.array([[np.cos(d),-np.sin(d)],[np.sin(d),np.cos(d)]]);o[s].append((a,b,P1[k,:2]+R_@(np.asarray(xy)-P0[k,:2]),None if yw is None else yw+d))
    return o
def longonly(pl,n,m):
    return {s:[q for j,q in enumerate(pl[s]) if q[1]-q[0]>=m or j in(0,len(pl[s])-1)] for s in pl}

def levelby(G,P,pl,sig=9):
    """height from the feet that bear: the floor of some captures is not flat"""
    n=len(G);b=balls(G,P);num=np.zeros(n);den=np.zeros(n)
    for s in pl:
        for a,e,_,_ in pl[s]: q=slice(max(a,0),min(e,n-1)+1);num[q]+=Z_B-np.median(b[s][q,2]);den[q]+=1
    k=np.where(den>0)[0];c=np.interp(np.arange(n),k,num[k]/den[k]);P=P.copy();P[:,2]+=gf(c,sig,mode='nearest');return P

def soles(G,P,cyc=False,it=5):
    """what is left: a lower sole in the air comes down, a sole under the floor comes up; only the legs move, the ends stay"""
    n=len(G);f=np.arange(n);k=smooth5(np.minimum(f,n-1-f)/10.);H=fk(G,P);tg={s:H[:,I[F+'Foot']].copy() for s,F in full.items()};pw={s:np.zeros(n) for s in'LR'};Gf={s:G[:,[I[F+'Foot'],I[F+'Toes']]].copy() for s,F in full.items()};G1=G;r=[]
    for _ in range(it):
        H=fk(G1,P);z={s:skinv(G1,H,SOLE[s])[...,2].min(1) for s in'LR'};m=np.minimum(z['L'],z['R']);e=np.maximum(m-.0015,0);r.append((round(float(m.max()*1000),1),round(float(-min(z['L'].min(),z['R'].min())*1000),1)))
        if e.max()<.0015 and min(z['L'].min(),z['R'].min())>-.0025: break
        for s in'LR': tg[s][:,2]+=k*(gf(np.maximum(.0005-z[s],0),1.5,mode='nearest')-gf(e*np.exp(-(z[s]-m)/.01),2.,mode='nearest'))
        g,_p=legs(G,P,tg,pw=pw)
        for s,F in full.items(): g[:,[I[F+'Foot'],I[F+'Toes']]]=Gf[s]
        G1=helpers2(g)
    G1[0]=G[0];G1[-1]=G[-1];print('   suelas: aire, hundida mm',r[0],'->',r[-1]);return G1
