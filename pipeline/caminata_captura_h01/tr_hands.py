"""hands resting on the clothes (or on the head): where the capture brings a hand to the body, the hand is carried to the surface of HER mesh (not inside,
not floating), the palm turns to lie on it, the fingers close until they touch, and the elbow opens until the forearm is out of the body too.
Only the arms change; the shoulders, trunk and the timing stay as captured.    tr_hands.py in.npz out.npz '{"cyc":1,"order":"RL","surf":"trunk","near":[0.02,0.05],"win":{"L":[[a,b,ease,weight]]}}'
surf 'trunk': depth measured outwards from the spine; 'head': from the centre of the head. near = gap (m) fully attracted / not attracted at all."""
import bpy,sys,json,numpy as np
from mathutils import Vector;from mathutils.bvhtree import BVHTree
from scipy.spatial.transform import Rotation as Ro;from scipy.ndimage import gaussian_filter1d as gf,median_filter
r=np.load('/home/claude/work/FC/rig.npz');N=[str(x) for x in r['names']];I={n:i for i,n in enumerate(N)};V=r['v'];W=r['W'];W=W/np.maximum(W.sum(1,keepdims=True),1e-9);tri=r['tri'];RR=r['R'].astype(float);RH=r['head'].astype(float);par=r['par']
ix=lambda f:[i for i,n in enumerate(N) if f(n)];FING=('Thumb','Index','Middle','Ring','Little');unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
isarm=lambda s:(lambda n:n.startswith(s) and ('LowerArm' in n or 'Hand' in n or any(k in n for k in FING)))
AW={s:W[:,ix(isarm(s))].sum(1) for s in('Left','Right')};UW={s:W[:,ix(lambda n:n.startswith(s) and ('UpperArm' in n or 'Elbow' in n))].sum(1) for s in AW};HW=W[:,I['Head']]
HV={s:np.where(W[:,ix(lambda n:n.startswith(s) and ('Hand' in n or any(k in n for k in FING)))].sum(1)>.95)[0] for s in AW};FV={s:np.where((W[:,ix(lambda n:n.startswith(s) and 'LowerArm' in n)].sum(1)>.95))[0][::2] for s in AW}
PV={s:np.where(W[:,ix(lambda n:n.startswith(s) and ('Hand' in n or 'Proximal' in n) and 'Thumb' not in n)].sum(1)>.9)[0] for s in AW}
def skin(G,H,vs=None):
    A=np.einsum('bij,bkj->bik',G,RR);t=H-np.einsum('bij,bj->bi',A,RH);w,v=(W,V) if vs is None else (W[vs],V[vs]);return np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',w,A),v)+w@t
def mesh(P,sel): T=tri[sel[tri].all(1)];return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in T])
class Surf:
    def __init__(s,tr,G,H,kind):
        s.tr=tr;s.kind=kind
        if kind=='head': s.c=H[I['Head']]+G[I['Head']]@RR[I['Head']].T@np.array([0,-.035,.10])
        else:
            hp,nk=H[I['Hips']],H[I['Neck']];s.up=unit(nk-hp);b=G[I['Chest']]@RR[I['Chest']].T@np.array([0,1.,0]);q=[hp-s.up*.35,hp]+[H[I[k]] for k in('Spine','Chest','UpperChest','Neck')]+[nk+s.up*.3];s.q=np.array(q)+b*.04;s.h=(s.q-hp)@s.up;s.o=hp
    def depth(s,X):
        """push needed to leave the surface along the outward direction (negative: gap), direction, point of the surface"""
        if s.kind=='head': c=np.tile(s.c,(len(X),1))
        else: h=(X-s.o)@s.up;c=np.stack([np.interp(h,s.h,s.q[:,j]) for j in range(3)],1)
        d=X-c
        if s.kind!='head': d=d-np.outer(d@s.up,s.up)
        R=np.linalg.norm(d,axis=1);u=d/np.maximum(R,1e-6)[:,None];p=np.full(len(X),-.3);Q=X.copy()
        for i in range(len(X)):
            o=c[i]+u[i]*.7;h=s.tr.ray_cast(Vector(o),Vector(-u[i]),.69)
            if h[0] is not None: Q[i]=h[0];p[i]=.7-h[3]-R[i]
        return p,u,Q
def twist(la,hd,F):
    q=Ro.from_matrix(la.T@hd@(RR[I[F+'LowerArm']].T@RR[I[F+'Hand']]).T).as_quat();return 2*np.arctan2(q[1],q[3])
CH={F:[i for i in range(len(N)) if isarm(F)(N[i]) or N[i].startswith('WeaponSocket_'+F[0])] for F in AW}
def pose(G,H,F,dw,phi,Rh,kf):
    """arm of one frame: wrist moved by dw, elbow swung phi (rad, + = away from the body), hand turned by Rh (world), finger curl factors"""
    G=G.copy();H=H.copy();u_,l_,h_=I[F+'UpperArm'],I[F+'LowerArm'],I[F+'Hand'];S,E,Wr=H[u_],H[l_],H[h_];a=np.linalg.norm(E-S);b=np.linalg.norm(Wr-E);T=Wr+dw;D=T-S;n=np.linalg.norm(D);m=min(n,(a+b)*.995);e=D/n;T=S+e*m
    k0=E-S;k0=unit(k0-(k0@e)*e);sg=1 if F=='Left' else -1;k=Ro.from_rotvec(e*phi*sg).apply(k0);x=(a*a-b*b+m*m)/(2*m);E2=S+e*x+k*np.sqrt(max(a*a-x*x,0))
    def al(R,p,q):   # smallest turn that takes direction p to q
        c=np.cross(p,q);s_=np.linalg.norm(c);return R if s_<1e-9 else Ro.from_rotvec(c/s_*np.arctan2(s_,p@q)).as_matrix()@R
    old=G.copy();G[u_]=al(G[u_],unit(E-S),unit(E2-S));G[l_]=al(G[l_],unit(Wr-E),unit(T-E2));H[l_]=E2;H[h_]=T;G[h_]=Rh@G[h_]
    tw=twist(G[l_],G[h_],F);G[I[F+'LowerArmTwist']]=G[l_]@Ro.from_rotvec([0,tw*.6,0]).as_matrix()@(RR[l_].T@RR[I[F+'LowerArmTwist']]);q=Ro.from_matrix(G[u_].T@G[l_]).as_rotvec();G[I[F+'ElbowHelper']]=G[u_]@Ro.from_rotvec(q*.5).as_matrix()
    for i in CH[F]:
        if i in(l_,h_): continue
        p=par[i];H[i]=H[p]+G[p]@RR[p].T@(RH[i]-RH[p])
        nm=N[i]
        if 'LowerArmTwist' in nm: continue
        L=old[p].T@old[i]
        f=[j for j,k_ in enumerate(FING) if k_ in nm]
        if f: R0=RR[p].T@RR[i];L=R0@Ro.from_rotvec(Ro.from_matrix(R0.T@L).as_rotvec()*kf[f[0]]).as_matrix()
        G[i]=G[p]@L
    i=I[F+'ElbowHelper'];H[i]=H[l_];return G,H
ex=lambda a:Ro.from_rotvec(a).as_matrix()
dirs=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))]
def inside(tr,p):
    v=0
    for d in dirs:
        o=Vector(p);n=0
        for _ in range(24):
            h=tr.ray_cast(o,d,3.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=3
def fine(G,H,fr,cyc,hold,it=4,lim=.05,arms=('Right','Left'),cap=.012,bias=(0,0,0)):
    """what is left: a hand or forearm vertex inside anything (trunk, head, legs, the other arm) pushes the wrist out by the shortest way"""
    n=len(G);G=G.copy();H=H.copy();best=(9.,G,H)
    parts=[lambda F:W[:,ix(lambda q:q in('Hips','Spine','Chest','UpperChest','Neck') or q.endswith('Shoulder'))].sum(1)>.5,lambda F:HW>.5,lambda F:W[:,ix(lambda q:any(k in q for k in('Leg','Knee')))].sum(1)>.6,lambda F:(AW[O_[F]]+UW[O_[F]])>.5];O_={'Left':'Right','Right':'Left'};rep=[]
    for i_ in range(it):
        worst=0;G0,H0=G.copy(),H.copy()
        for F in arms:
            e=np.zeros((len(fr),3));vs=np.r_[HV[F][::2],FV[F][::3]]
            for j,f in enumerate(fr):
                P=skin(G[f],H[f]);b=AW[F]+UW[F]<.3
                for pf in parts:
                    tr=mesh(P,b&pf(F));q=[]
                    for i in vs:
                        l,nn,_,ds=tr.find_nearest(Vector(P[i]),lim)
                        if l is not None and ds>.0025 and (Vector(P[i])-l).dot(nn)<0 and inside(tr,P[i]): q.append((ds,i,np.array(l)-P[i]))
                    if len(q)>2: q.sort(key=lambda x:x[0]);v=np.mean([x[2] for x in q[-6:]],0);v=v/max(np.linalg.norm(v),1e-9)*(q[-3][0]-.001)+np.array(bias)*(q[-3][0]-.001);e[j]+=v;worst=max(worst,q[-3][0])
            if cyc: m=len(e)-1;z=np.concatenate([e[:-1]]*3);e=np.vstack([gf(z,1.3,axis=0)[m:2*m],gf(z,1.3,axis=0)[m:m+1]])*1.15
            else: e=gf(e,1.3,axis=0,mode='nearest')*1.15*hold[:,None]
            k=np.linalg.norm(e,axis=1,keepdims=True);e*=np.minimum(1,cap/np.maximum(k,1e-9));Y=CubicSpline(fr,e,bc_type='periodic' if cyc else 'natural',axis=0)(np.arange(n))
            if np.abs(Y).max()>2e-4:
                for f in range(n): G[f],H[f]=pose(G[f],H[f],F,Y[f],0.,np.eye(3),np.ones(5))
        rep.append(round(worst*1000,1));best=min(best,(worst,G0,H0),key=lambda x:x[0]);cap=cap*.8
        if worst<.003: break
    print('   limpieza final, hundido mm por pasada',rep,flush=True);return best[1],best[2]
from scipy.interpolate import CubicSpline
def run(fi,fo,c):
    d=dict(np.load(fi));G=d['G'].astype(float);H=d['H'].astype(float);n=len(G);cyc=c.get('cyc',0);st=c.get('step',4);fr=np.unique(np.r_[np.arange(0,n-1,st),n-1]);kind=c.get('surf','trunk');g1,g0=c.get('near',[.02,.05]);off=c.get('off',.001);rep={}
    done=[]
    for o,v in c.get('shift',{}).items():   # placement on the body, in the axes of the chest (left, back, up), m
        F={'L':'Left','R':'Right'}[o];R=G[:,I['Chest']]@RR[I['Chest']].T
        k=np.ones(n)
        if len(v)>3: a,b,e=v[3:];x=np.clip(np.minimum((np.arange(n)-a)/e+1,(b-np.arange(n))/e+1),0,1);k=x*x*(3-2*x)
        for f in range(n): G[f],H[f]=pose(G[f],H[f],F,R[f]@np.array(v[:3],float)*k[f],0.,np.eye(3),np.ones(5))
    for o in c.get('order','RL'):
        redo=o.islower();o=o.upper();F={'L':'Left','R':'Right'}[o];O='Right' if F=='Left' else 'Left';sel=(AW[F]+UW[F]<.3)&((HW>.3) if kind=='head' else (HW<.5));
        if O not in done or redo: sel&=AW[O]<.3   # small letter in the order: second look, without the other forearm
        S=[];pn=RR[I[F+'Hand']].T@np.array([0,0,-1.]);wi=np.zeros(n);force=c.get('win',{}).get(o)
        if force:
            t=np.arange(n)
            for a,b,e,w in force: x=np.clip(np.minimum((t-a)/e+1,(b-t)/e+1),0,1);wi=np.maximum(wi,w*x*x*(3-2*x))
        out=[]
        for f in fr:
            P=skin(G[f],H[f]);s=Surf(mesh(P,sel),G[f],H[f],kind);S.append(s);p,u,Q=s.depth(P[HV[F]]);h0=np.percentile(p,c.get('pct',98));x=np.clip((h0+g0)/(g0-g1),0,1);cw=x*x*(3-2*x)
            if force is not None: cw=wi[f]
            out.append([h0,cw])
        out=np.array(out);cw=gf(out[:,1],1.5,mode='wrap' if 0 else 'nearest');X=[]
        for j,f in enumerate(fr):
            s=S[j];dw=np.zeros(3);phi=0.;rh=np.zeros(3);k0=1-(0 if F in done else c.get('open',.55))*cw[j];kf=np.full(5,k0);kf[0]=1-(0 if F in done else .3)*cw[j]
            for it in range(4):
                g,h=pose(G[f],H[f],F,dw,phi,ex(rh),kf);P=skin(g,h,HV[F]);p,u,Q=s.depth(P);hm=np.percentile(p,c.get('pct',98));ok=p>-.12
                if cw[j]>.02 and ok.sum()>20 and it<3:
                    q,_u=Q[ok],u[ok].mean(0);m=q-q.mean(0);nn=np.linalg.svd(m,full_matrices=False)[2][2];nn*=np.sign(nn@_u);nn=unit(nn+_u*.6);pw=g[I[F+'Hand']]@pn;v=np.cross(pw,-nn);sn=np.linalg.norm(v);an=np.arctan2(sn,pw@-nn);R=ex(v/max(sn,1e-9)*min(an,np.radians(c.get('turn',55)))*c.get('align',.75)*cw[j]*(.7 if it else 1))
                    rn=Ro.from_matrix(R@ex(rh)).as_rotvec();a=np.linalg.norm(rn);lim=np.radians(c.get('turn',55));rh=rn*min(1,lim/max(a,1e-9));g,h=pose(G[f],H[f],F,dw,phi,ex(rh),kf);P=skin(g,h,HV[F]);p,u,Q=s.depth(P);hm=np.percentile(p,c.get('pct',98))
                hh=hm+off*(hm>-.0005 or cw[j]>0);mv=max(hm+off,0) if cw[j]<.02 else (hm+off if hm>0 else (hm+off)*cw[j]);far=np.argsort(-p)[:max(5,len(p)//12)];dw=dw+unit(u[far].mean(0))*np.clip(mv,-.06,.2)
                best=None;gm=c.get('gmax',106);gm=gm.get(o,106) if isinstance(gm,dict) else gm
                for ph in np.radians([a for a in(0,8,16,24,32,42,52,64,78,92,106,-8,-16,-24) if a<=gm]):
                    g,h=pose(G[f],H[f],F,dw,ph,ex(rh),kf);p,_,_=s.depth(skin(g,h,FV[F]));co=max(np.percentile(p,97)+.002,0)*1000+np.maximum(p,0).mean()*1500+abs(np.degrees(ph))*.12+abs(np.degrees(ph-phi))*.04
                    if best is None or co<best[0]: best=(co,ph)
                phi=best[1]
            # fingers close until they touch
            if cw[j]>.05:
                for q,k_ in enumerate(FING):
                    vs=np.where(W[:,ix(lambda n:n.startswith(F) and k_ in n)].sum(1)>.8)[0];bk=kf[q]
                    for k in (np.arange(1.3,-.35,-.15) if F not in done else np.arange(1.6,-.05,-.2)):
                        kk=kf.copy();kk[q]=k;g,h=pose(G[f],H[f],F,dw,phi,ex(rh),kk);p,_,_=s.depth(skin(g,h,vs));bk=k
                        if np.percentile(p,95)<.0015: break
                    kf[q]=kf[q]*(1-cw[j])+bk*cw[j]
            X.append(np.r_[dw,phi,rh,kf])
        X=np.array(X)
        def sm(y,s_):
            if cyc: e=len(y)-1;z=np.concatenate([y[:-1]]*3);return np.vstack([gf(z,s_,axis=0)[e:2*e],gf(z,s_,axis=0)[e:e+1]])
            return gf(y,s_,axis=0,mode='nearest')
        md=median_filter(X,size=(3,1),mode='nearest');sg=c.get('sm',2.2);X=sm(md,sg)
        # a second, short pass of the push only, on the smoothed solution
        for it in range(3):
            e=np.zeros((len(fr),3))
            for j,f in enumerate(fr):
                g,h=pose(G[f],H[f],F,X[j,:3],X[j,3],ex(X[j,4:7]),X[j,7:]);p,u,Q=S[j].depth(skin(g,h,HV[F]));hm=np.percentile(p,c.get('pct',98))+off;far=np.argsort(-p)[:max(5,len(p)//12)];e[j]=unit(u[far].mean(0))*(max(hm,0) if hm>0 else max(hm,-.03)*cw[j])
            X[:,:3]+=sm(e,1.2)
        if not cyc and c.get('ends',1):   # the joins stay exact
            t=np.minimum(fr,n-1-fr)/c.get('end_ease',14);t=np.clip(t,0,1);t=(t*t*(3-2*t))[:,None]
            e0,e1=c.get('free',[0,0]);hold=np.ones(len(fr));
            k=np.where(fr<n/2,np.where(e0,1,t[:,0]),np.where(e1,1,t[:,0]))[:,None];X=X*k+np.r_[np.zeros(7),np.ones(5)]*(1-k)
        Y=CubicSpline(fr,X,bc_type='periodic' if cyc else 'natural',axis=0)(np.arange(n)) if not cyc or np.allclose(X[0],X[-1]) else None
        for f in range(n): G[f],H[f]=pose(G[f],H[f],F,Y[f,:3],Y[f,3],ex(Y[f,4:7]),Y[f,7:])
        ck=[]
        for j,f in enumerate(fr):
            p,_,_=S[j].depth(skin(G[f],H[f],HV[F]));q,_,_=S[j].depth(skin(G[f],H[f],FV[F]));ck.append((out[j,0],np.percentile(p,98),np.percentile(q,97)))
        ck=np.array(ck)*1000;print(F,'mano: hundida antes',ck[:,0].max().round(),'mm | despues: dentro max',ck[:,1].max().round(1),', con contacto pedido, holgura mm p50/max',(-np.percentile(ck[cw>.9,1],[50,0]).round(1)).tolist() if (cw>.9).any() else '-','| antebrazo dentro max',ck[:,2].max().round(1),'| codo grados',np.degrees(Y[:,3]).min().round(),np.degrees(Y[:,3]).max().round(),'giro mano max',np.degrees(np.linalg.norm(Y[:,4:7],axis=1)).max().round(),'contacto en',(cw>.5).mean().round(2),flush=True)
        done.append(F);rep[o]=dict(cw=cw,fr=fr,h=ck)
    if c.get('fine',1): e0,e1=c.get('free',[0,0]);ee=c.get('end_ease',14);t=np.minimum(np.clip(fr/ee,0,1)+e0,np.clip((n-1-fr)/ee,0,1)+e1).clip(0,1);G,H=fine(G,H,fr,cyc,t*t*(3-2*t),it=c.get('it',4),bias=c.get('bias',[0,0,0]),lim=c.get('lim',.05),cap=c.get('cap',.012))
    d['G']=G;d['H']=H;d['mano_L']=np.interp(np.arange(n),fr,rep['L']['cw']) if 'L' in rep else 0;d['mano_R']=np.interp(np.arange(n),fr,rep['R']['cw']) if 'R' in rep else 0;np.savez(fo,**d)
def only_fine(fi,fo,c):
    d=dict(np.load(fi));G=d['G'].astype(float);H=d['H'].astype(float);n=len(G);fr=np.unique(np.r_[np.arange(0,n-1,c.get('step',6)),n-1]);t=np.clip(np.minimum(fr,n-1-fr)/c.get('end_ease',14),0,1);d['G'],d['H']=fine(G,H,fr,c.get('cyc',0),t*t*(3-2*t),it=c.get('it',8),lim=c.get('lim',.1),cap=c.get('cap',.03),bias=c.get('bias',[0,0,0]));np.savez(fo,**d)
if __name__=='__main__' and len(sys.argv)>4: only_fine(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]))
elif __name__=='__main__': run(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]) if len(sys.argv)>3 else {})
