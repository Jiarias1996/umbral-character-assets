"""Idle / Start / Stop clips made only of captured motion: crossfades between retargeted captures, one foot at a time.
A foot changes from one capture to the other while it is in the air, so a planted foot never slides; the gait phase of
both captures is matched by their heel strikes; the legs are solved again on the blended pelvis and feet.
  python compose.py outdir"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as gf
import os;W_=os.environ.get('W_','/home/claude/work/');rig=np.load(W_+'rig.npz');N=[str(x) for x in rig['names']];I={n:i for i,n in enumerate(N)};par=rig['par'];RH=rig['head'];RR=rig['R']
full={'L':'Left','R':'Right'};unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
LT={s:np.linalg.norm(RH[I[F+'LowerLeg']]-RH[I[F+'UpperLeg']]) for s,F in full.items()};LS={s:np.linalg.norm(RH[I[F+'Foot']]-RH[I[F+'LowerLeg']]) for s,F in full.items()};hc=(RH[I['LeftUpperLeg']]+RH[I['RightUpperLeg']])/2
def smoothstep(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def slerp(A,B,w): return A@Ro.from_rotvec(Ro.from_matrix(np.einsum('...ji,...jk->...ik',A,B).reshape(-1,3,3)).as_rotvec()*np.broadcast_to(w,A.shape[:-2]).reshape(-1,1)).as_matrix().reshape(A.shape)
class Clip:
    def __init__(s,nz,cyc=True):
        d=np.load(nz);s.G=d['G'];s.H=d['H'];s.L=len(s.G)-1;s.TV=np.array(d['TV']) if 'TV' in d else np.array([0,-float(d['travel']),0]);s.ev=json.loads(str(d['ev']));s.fps=float(d['fps']);s.src=d
        s.DR=np.einsum('nij,kj->nik',s.G[:,I['Hips']],RR[I['Hips']]);s.P=s.H[:,I['Hips']]-np.einsum('nij,j->ni',s.DR,RH[I['Hips']]-hc);s.A={k:s.H[:,I[F+'Foot']] for k,F in full.items()}
    def at(s,x):   # fractional frames, any number of cycles
        k=np.floor(x/s.L);y=x-k*s.L;i=np.minimum(y.astype(int),s.L-1);w=y-i;o=k[:,None]*s.TV
        return dict(G=slerp(s.G[i],s.G[i+1],w[:,None]),P=s.P[i]*(1-w)[:,None]+s.P[i+1]*w[:,None]+o,**{k_:a[i]*(1-w)[:,None]+a[i+1]*w[:,None]+o for k_,a in s.A.items()})
    def phase(s,strikes):   # strikes: [(frame, phase)]
        f,p=zip(*sorted(strikes));a=PchipInterpolator(f,p);b=PchipInterpolator(p,f);return a,a.derivative(),b
def ease_reach(G,P,A,mx=.9955,it=14):
    """lower the pelvis a little, smoothly, where a leg would over-extend"""
    DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);need=np.zeros(len(P))
    for s,F in full.items():
        Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc);l=(LT[s]+LS[s])*mx;hor=np.linalg.norm((A[s]-Hp)[:,:2],axis=1);need=np.minimum(need,A[s][:,2]+np.sqrt(np.maximum(l*l-hor*hor,1e-6))-Hp[:,2])
    e=need[0],need[-1];cur=np.zeros(len(P));m=len(P);hold=smoothstep(np.arange(m)/20)*smoothstep((m-1-np.arange(m))/20)
    from scipy.ndimage import minimum_filter1d
    for _ in range(it):
        q=np.minimum(need-cur,0)
        if q.min()>-3e-4: break
        cur+=1.15*gf(minimum_filter1d(q,7),6)
    return P+np.c_[np.zeros(m),np.zeros(m),cur*hold]
def solve(G,P,A):
    """legs by IK on the blended pelvis and feet, then forward kinematics"""
    n=len(G);G=G.copy();P=ease_reach(G,P,A);DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);over=0
    for s,F in full.items():
        Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc);d=A[s]-Hp;D=np.linalg.norm(d,axis=1);a,b=LT[s],LS[s];over=max(over,(D/(a+b)).max());D=np.minimum(D,(a+b)*.9995);e=unit(d)
        hx=G[:,I[F+'UpperLeg'],:,0];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);x=(a*a-b*b+D*D)/(2*D);h=np.sqrt(np.maximum(a*a-x*x,0));fw=np.cross(hx,e);fw*=np.sign((fw@np.array([0,0,0.])[:,None])+(fw*np.einsum('nij,j->ni',DR,[0,-1,0])).sum(1,keepdims=True));k=Hp+e*x[:,None]+fw*h[:,None]
        def fr(y): y=unit(y);return np.stack([hx,y,np.cross(hx,y)],-1)
        G[:,I[F+'UpperLeg']]=fr(k-Hp);G[:,I[F+'LowerLeg']]=fr(Hp+e*D[:,None]-k);G[:,I[F+'KneeHelper']]=slerp(G[:,I[F+'UpperLeg']],G[:,I[F+'LowerLeg']],.5)
    H=np.zeros((n,len(N),3))
    for i,b in enumerate(N):
        if b=='Root': continue
        if b=='Hips': H[:,i]=P+np.einsum('nij,j->ni',DR,RH[i]-hc)
        else: p=par[i];H[:,i]=H[:,p]+np.einsum('nij,kj,k->ni',G[:,p],RR[p],RH[i]-RH[p])
    return G,H,over
LEGS={s:[I[F+x] for x in('Foot','Toes')] for s,F in full.items()}
def mix(a,b,w,wf,C):
    """a,b: samples; w pelvis/upper-body weight; wf[s] foot weight; C offset of b"""
    G=slerp(a['G'],b['G'],w[:,None]);A={}
    for s in full:
        for i in LEGS[s]: G[:,i]=slerp(a['G'][:,i],b['G'][:,i],wf[s])
        A[s]=a[s]*(1-wf[s])[:,None]+(b[s]+C)*wf[s][:,None]
    return dict(G=G,P=a['P']*(1-w)[:,None]+(b['P']+C)*w[:,None],**A)
def warp(A,B,pa,pb,x0,y_of,n,w_of):
    """advance both captures together by gait phase; the rate goes from A's to B's"""
    fa,da,ia=pa;fb,db,ib=pb;ph=float(fa(x0));X=[];Y=[];sub=8
    for k in range(n):
        x=float(ia(ph));y=float(ib(ph));X.append(x);Y.append(y)
        for _ in range(sub): x=float(ia(ph));y=float(ib(ph));w=w_of(ph);ph+=((1-w)*float(da(x))+w*float(db(y)))/sub
    return np.array(X),np.array(Y)
def root(P,p0,p1,r0,r1,v0,v1,fps):
    n=len(P);t=np.arange(n)/(n-1);y=P[:,1]-((p0-r0)*(1-t)+(p1-r1)*t);e=60;ext=np.r_[y[0]+v0*np.arange(-e,0)/fps,y,y[-1]+v1*np.arange(1,e+1)/fps];g=gf(ext,.16*fps)[e:-e];g=g+(r0-g[0])*(1-smoothstep(t*3))+(r1-g[-1])*smoothstep((t-2/3)*3);return np.c_[np.zeros(n),g,np.zeros(n)]
def save(name,G,H,R,src,**k):
    G=G.copy();G[:,I['Root']]=RR[I['Root']];H=H.copy();H[:,I['Root']]=R;np.savez(f'{sys.argv[1]}/{name}.npz',names=N,G=G,H=H,fps=120.,travel=abs(R[-1,1]-R[0,1]),TV=R[-1]-R[0],ev=json.dumps({'L':[],'R':[]}),**k);print(name,len(G)-1,'cuadros',round((len(G)-1)/120,2),'s avance',round(float(abs(R[-1,1]-R[0,1])),2))
if __name__=='__main__':
    cf=json.load(open(W_+'compose.json'));S=Clip(W_+'ss.npz');W=Clip(W_+'c0702.npz');Id=Clip(W_+'id.npz')
    # ---- idle on the stance of the start take ----
    f0={s:S.A[s][0] for s in full};ms=(f0['L']+f0['R'])/2;mi=(Id.A['L'].mean(0)+Id.A['R'].mean(0))/2;n=Id.L+1;G=Id.G.copy()
    for s in full:
        for i in LEGS[s]: G[:,i]=S.G[0,i]
    P=Id.P-np.outer(np.arange(n)/Id.L,Id.P[-1]-Id.P[0])-[mi[0],mi[1],0]+[ms[0],ms[1],0]+np.array([0,cf.get('idle_dy',0),cf.get('idle_dz',0)]);A={s:np.tile(f0[s],(n,1)) for s in full};IG,IH,ov=solve(G,P,A);print('quieto alcance',round(ov,4))
    save('Idle',IG,IH,np.zeros((n,3)),None);idl=dict(G=IG,P=P,**A)
    def idle(k): k=np.mod(k,Id.L).astype(int);return dict(G=idl['G'][k],P=idl['P'][k],**{s:idl[s][k] for s in full})
    ps=S.phase([(138,1),(224,1.5),(297,2),(373,2.5),(443,3),(520,3.5),(577,4),(654,4.5)]+[(40,.4),(740,5.0)])
    st=[(f+c*W.L,.0+p+2*c) for c in(-1,0,1,2) for f,p in((10,.5),(70,1),(136,1.5),(202,2))];pw=W.phase(st)
    # ---- start: idle -> captured start -> walk, ends exactly on walk frame 0 ----
    c=cf['start'];s0=c['s0'];phE=2.5-.5+.5  # the walk frame 0 sits just before the right heel strike (phase .5, 2.5 ...)
    a0,a1=c['win'];fa=ps[0];wA,wB=float(fa(a0)),float(fa(a1));w_of=lambda p:float(smoothstep((p-wA)/(wB-wA)))
    nA=int(a0-s0);X0=np.arange(s0,a0,1.);endph=float(pw[0](W.L));X,Y=warp(S,W,ps,pw,a0,None,2000,w_of);ph=pw[0](Y);m=int(np.searchsorted(Y,W.L));X,Y=X[:m+1],Y[:m+1];Y=Y-(Y[-1]-W.L)*smoothstep((np.arange(m+1)-(m-60))/60)
    k=np.arange(m+1);wp=smoothstep((ps[0](X)-wA)/(wB-wA));wp[-1]=1;a=S.at(X);b=W.at(Y);mid=int(np.argmin(abs(wp-.5)));C=np.array([0,a['P'][mid,1]-b['P'][mid,1],0]);wf={}
    for s,(u,v) in c['feet'].items(): wf[s]=smoothstep((X-u)/(v-u))
    mx=mix(a,b,wp,wf,C);pre=S.at(X0);cat={q:np.concatenate([pre[q],mx[q]]) for q in mx};T=len(cat['G']);wi=1-smoothstep(np.arange(T)/c['idle_blend']);ii=idle(np.arange(T))
    fin=mix(cat,ii,wi,{s:wi for s in full},np.zeros(3));G,H,ov=solve(fin['G'],fin['P'],{s:fin[s] for s in full});vw=W.TV[1]/W.L*120
    R=root(fin['P'],fin['P'][0,1],fin['P'][-1,1],0,C[1]+W.TV[1],0,vw,120);R[:,0]=0;save('Walk_Start',G,H,R,None,X=np.r_[X0,X],Y=np.r_[X0*0-1,Y],w=np.r_[X0*0,wp]);print('  alcance',round(ov,4),'C',C.round(3),'mezcla con la caminata en cuadros',len(X0),'a',len(X0)+int(np.argmax(wp>.999)))
    # ---- stop: walk frame 0 -> captured stop -> idle frame 0 ----
    c=cf['stop'];a0,a1=c['win'];wA,wB=float(fa(a0)),float(fa(a1));p0=float(pw[0](W.L));w_of=lambda p:float(smoothstep((p-wA)/(wB-wA)))
    Y,X=warp(W,S,pw,ps,float(W.L),None,900,w_of);m=int(np.argmax(X>=max([a1]+[v for u,v in c['feet'].values()])));Y,X=Y[:m+1],X[:m+1];wp=smoothstep((ps[0](X)-wA)/(wB-wA));a=W.at(Y);b=S.at(X);a={q:(v-W.TV if q!='G' else v) for q,v in a.items()};mid=int(np.argmin(abs(wp-.5)));C=np.array([0,a['P'][mid,1]-b['P'][mid,1],0]);wf={s:smoothstep((X-u)/(v-u)) for s,(u,v) in c['feet'].items()};mx=mix(a,b,wp,wf,C)
    X1=np.arange(X[-1]+1,c['end']+1);post=S.at(X1);post={q:(v+C if q!='G' else v) for q,v in post.items()};cat={q:np.concatenate([mx[q],post[q]]) for q in mx};T=len(cat['G']);wi=smoothstep((np.arange(T)-(T-1-c['idle_blend']))/c['idle_blend']);ii=idle(np.arange(T)-(T-1));fin=mix(cat,ii,wi,{s:wi for s in full},C+S.TV);G,H,ov=solve(fin['G'],fin['P'],{s:fin[s] for s in full})
    R=root(fin['P'],fin['P'][0,1],fin['P'][-1,1],0,C[1]+S.TV[1],vw,0,120);save('Walk_Stop',G,H,R,None,X=np.r_[X,X1],Y=np.r_[Y-W.L,X1*0-1],w=np.r_[1-wp,X1*0]);print('  alcance',round(ov,4),'C',C.round(3),'mezcla hasta',m,'de',T)
