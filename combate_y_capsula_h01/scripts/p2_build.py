"""builds guard, punches and kicks: pk_build.py clip [clip ...]      output PK/cmp"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from p2_lib import *
import p2_clip as PC,json
OUT=PK+'cmp/'
from gp_build import overlay,curve,sample,warp,mixpose,rootpath,REG
IDLE=(IG[0],IH[0,1]);OFFI=IH[0,1]*[1,1,0];FIST=fist();HALF=sl(IL,FIST,np.full(len(N),.45));Z_B=float(np.mean([RH[I[F+'Toes'],2] for F in full.values()]))
yawof=lambda G,F:np.arctan2(*(lambda y:(y[...,1],y[...,0]))(np.einsum('...ij,j->...i',G@RR[I[F+'Foot']].T,np.array([1.,0,0]))))      # from the side axis: stays good when the heel is high
Rz=lambda a:Ro.from_rotvec(np.stack([0*a,0*a,a],-1)).as_matrix()
def smoothw(f,a,b): return smooth5((f-a)/max(b-a,1e-6))
def setfing(G,fg):
    for i in FING: G[:,i]=G[:,par[i]]@fg[:,i]
    return G
_r=np.random.default_rng(7);VARF=np.zeros(len(N))
for _F in('Left','Right'):
    for _d,_v in(('Index',-.55),('Middle',-.1),('Ring',.15),('Little',-.35),('Thumb',-.5)): VARF[[i for i,b in enumerate(N) if b.startswith(_F+_d)]]=_v*(1 if _F=='Left' else .6)+_r.uniform(-.12,.12)
lev=lambda x:x+np.clip(x,0,1)*np.clip(1-x,0,1)*VARF*1.6        # a loose fist is never even: every finger has its own lag, a tight one is
G0=.80                                                        # how closed the fists are in the guard: they only clench for the blow
def fingers(n,keys,A=None,B=None):
    """0 relaxed hand of Idle, 1 fist"""
    w=curve(keys,n);return np.stack([sl(IL,FIST,lev(float(x))) for x in w])
def feet(G,P,plants,rot=None,piv_k=None,bump=.03):
    """feet on their marks. plants: side -> [(f0,f1,ball xy,yaw)]; between two marks the captured path is kept, shifted from one mark to the other. returns G with the feet, ankle targets, planted weight"""
    G=G.copy();n=len(G);f=np.arange(n);H=FK(G,P,np.zeros((n,3)));tg={};pw={}
    for s,F in full.items():
        i,j=I[F+'Foot'],I[F+'Toes'];bc=H[:,j].copy();R=G[:,i]@RR[i].T;ya=np.unwrap(yawof(G[:,i],F));iv=plants[s];off=np.zeros((n,3));yo=np.zeros(n);pl=np.zeros(n)
        mk=[(a,b,np.r_[xy,Z_B],yw) for a,b,xy,yw in iv]
        for a,b,p,yw in mk: q=slice(max(a,0),min(b,n-1)+1);off[q]=p-bc[q];yo[q]=(yw-ya[q]+np.pi)%(2*np.pi)-np.pi if yw is not None else 0;pl[q]=1
        # a small pivot of the planted foot stays: the captured turn about the ball, without drift
        for (a0,b0,p0,_),(a1,b1,p1,_2) in zip(mk,mk[1:]):
            u=(f[b0:a1+1]-b0)/(a1-b0);w0=1-smooth5(u/.5);w1=smooth5((u-.5)/.5);m0=(off[b0]+off[a1])/2*FREE;ym=(yo[b0]+yo[a1])/2*FREE;mid=1-w0-w1;off[b0:a1+1]=off[b0]*w0[:,None]+off[a1]*w1[:,None]+m0*mid[:,None];yo[b0:a1+1]=yo[b0]*w0+yo[a1]*w1+ym*mid
        ball=bc+off
        for (a0,b0,p0,_),(a1,b1,p1,_2) in zip(mk,mk[1:]):          # a step always clears the floor
            if np.linalg.norm(p1-p0)<.02 and ball[b0:a1+1,2].max()>.12: continue
            u=(f[b0:a1+1]-b0)/(a1-b0);hop=Z_B+bump*np.sin(np.pi*u**.9)**1.7
            if .02<np.linalg.norm(p1-p0)<.42 and ball[b0:a1+1,2].max()<.14: q=smooth5(np.clip((u-.06)/.86,0,1));ball[b0:a1+1]=p0+(p1-p0)*q[:,None];yg=(ya+yo)[[b0,a1]];yo[b0:a1+1]=yg[0]+(yg[1]-yg[0])*q-ya[b0:a1+1];ball[b0:a1+1,2]=hop
            else: ball[b0:a1+1,2]=np.maximum(ball[b0:a1+1,2],hop)
        Y=Rz(ya);T=tr(Y)@R;rv=Ro.from_matrix(T).as_rotvec();m=np.degrees(np.linalg.norm(rv,axis=1));k=smooth5((m-3)/8);pls=gf(pl,2.5,mode='nearest');g=pls*k+(1-pls)
        rp=rv.copy();rp[:,0]=np.where(rv[:,0]<0,rv[:,0]*(1-pls),rv[:,0]) if TOEUP<0 else np.where(rv[:,0]>0,rv[:,0]*(1-pls),rv[:,0]);rp[:,1:]*=(1-.75*pls)[:,None];T=Ro.from_rotvec(rp*g[:,None]).as_matrix()
        piv=gf(ya+yo,2,mode='nearest')
        if piv_k and s in piv_k:            # the foot turns on its ball with the captured pelvis: k of its turn, soft limit in degrees
            k_,mx_=piv_k[s];hx=np.einsum('nij,j->ni',G[:,1]@RR[1].T,np.array([1.,0,0]));hy=np.unwrap(np.arctan2(hx[:,1],hx[:,0]));d_=gf(k_*np.degrees(hy-np.interp(f,[0,n-1],[hy[0],hy[-1]])),3,mode='nearest');d_=mx_*np.tanh(d_/mx_)*smoothw(f,0,8)*(1-smoothw(f,n-12,n-2));piv=piv+np.radians(d_)*pls
        if rot and s in rot: piv=piv+np.radians(curve(rot[s],n))
        ex=np.radians(curve(rot[s],n)) if rot and s in rot else 0*ya
        D=sl(Rz(gf(yo,2,mode='nearest')+ex)@R,Rz(piv)@T,pls);G[:,i]=D@RR[i];flat=Rz(piv);G[:,j]=sl(D@RR[j],flat@RR[j],pls);tg[s]=ball-np.einsum('nij,j->ni',D,BALL[s]);pw[s]=pls
    return G,tg,pw
def floorfix(G,P,tg,pw,it=4):
    """the sole touches the floor where the foot is planted and never goes through it"""
    tg={k:v.copy() for k,v in tg.items()}
    for k in range(it):
        G1,P1=legs(G,P,tg,pw=pw);H=FK(G1,P1,np.zeros((len(G),3)))
        for s in tg: z=skinv(G1,H,SOLE[s])[...,2].min(1);e=np.where(z<.001,.001-z,0)*(1-pw[s])+pw[s]*(.001-z);tg[s][:,2]+=gf(e,1.,mode='nearest') if k<it-1 else e
    return legs(G,P,tg,pw=pw)+(tg,)
TOEUP=-1;FREE=0.     # in the air the leg is the captured one; the marks only rule near the floor
def helpersf(G,fg): return setfing(helpers(G,fg),fg)
def pin(G,P,A,B,k0=10,k1=14):
    L=LOC(G);n=len(G);f=np.arange(n);P=P.copy()
    for pz,w in((A,smooth5(1-f/k0)),(B,smooth5(1-(n-1-f)/k1))):
        if pz is None: continue
        Gt,Pt=pz;e=0 if w[0]==1 else n-1;Lt=LOC(Gt[None])[0];d=Ro.from_matrix(tr(L[e])@Lt).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*d[None]).reshape(-1,3)).as_matrix().reshape(L.shape);P+=w[:,None]*(Pt-P[e])
    return GLO(L),P
def measure(nm,G,H,root,hit):
    """contact, speed, reach, balance"""
    o=dict(s=round((len(G)-1)/120,3));c0=H[0,1]*[1,1,0]
    for s,part,f in hit:
        b=full[s]+('IndexProximal' if part=='puño' else 'LowerLeg' if part=='rodilla' else 'Toes');p=H[:,I[b]];
        if part=='puño': p=(H[:,I[full[s]+'IndexProximal']]+H[:,I[full[s]+'MiddleProximal']])/2
        v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120;d=p[f]-c0;q=slice(max(0,f-14),f+1)
        o.setdefault('golpes',[]).append(dict(parte=f'{part} {s}',cuadro=int(f),s=round(f/120,3),punto_m=[round(float(x),3) for x in (d[0],-d[1],p[f][2])],rumbo=round(float(np.degrees(np.arctan2(d[0],-d[1]))),1),vel_max=round(float(v[q].max()),1)))
    return o
GR=dict(L=np.array([.20,-.27]),R=np.array([-.144,.0126]));GY=dict(L=np.radians(6.),R=np.radians(-26.));GPEL=np.array([.032,-.122])      # footprints of the guard seen from Idle
GO=OFFI[:2]-GPEL;GM={s:GR[s]+GO for s in'LR'}                     # the same, seen from the Root of the guard clips
def balls(G,P):
    H=FK(G,P,np.zeros((len(G),3)));return {s:H[:,I[F+'Toes']] for s,F in full.items()}
def settle(m,sup,at=(0,0),dz=0.,o0=None,o1=None,slow=14):
    """puts the capture over the guard footprints: the support feet fall on their marks, at the start and at the end"""
    G,P=m['G'],m['P'].copy();n=len(G);b=balls(G,P);z=np.minimum(b['L'][:,2],b['R'][:,2]);P[:,2]+=Z_B-gf(z,slow,mode='nearest')+dz;c=np.mean([b[s][:,:2] for s in sup],0);mk=np.mean([GM[s] for s in sup],0);d=mk+np.array(at)-c
    e0=d[:6].mean(0) if o0 is None else d[o0];e1=d[-6:].mean(0) if o1 is None else d[o1];w=smooth5(np.arange(n)/(n-1))[:,None];P[:,:2]+=e0*(1-w)+e1*w;return dict(m,P=P)
def guard():
    d=np.load(PK+'src/GUARD.npz');return d['G'],d['P']
def Fight_Idle(T=1.28,K=26):
    """56_04, 226 to 356: an actor with the fists up, waiting. Slowed 1.25x, two rounds: the second, calmer, and the slow sway of Idle on top so that it does not read as a loop"""
    t=take('56_04',190,400,(226,380),face=290,hz=9,mirror=False);a=226-190;L=130
    Lc=LOC(t['G']);P=t['P'];n1=L+1;x=np.arange(n1)+a
    w=smooth5((np.arange(n1)-(L-K))/K)        # the end goes into the frames before the start
    pre=np.clip(x-L,0,None);Lc=np.stack([sl(Lc[i],Lc[j],np.full(len(N),u)) if u>0 else Lc[i] for i,j,u in zip(x,pre,w)]);P1=P[x]*(1-w)[:,None]+(P[pre]+(P[a+L-K:a+L].mean(0)-P[a-K:a].mean(0))*[0,0,0])*w[:,None];P1=P1-np.linspace(0,1,n1)[:,None]*0
    Lc[-1]=Lc[0];P1[-1]=P1[0];n=int(round(L*T));xs=np.linspace(0,L,n+1);Lc=np.stack([sample(Lc[:,i],xs) for i in range(len(N))],1);P1=sample(P1,xs)
    u,_,v=np.linalg.svd(gf(Lc[:-1],3,axis=0,mode='wrap'));Lc=u@v;P1=gf(P1[:-1],3,axis=0,mode='wrap')
    mean=np.stack([Ro.from_matrix(Lc[:,i]).mean().as_matrix() for i in range(len(N))]);dv=Ro.from_matrix((tr(mean)[None]@Lc).reshape(-1,3,3)).as_rotvec().reshape(n,-1,3);pm=P1.mean(0)
    dv=np.concatenate([dv,dv*.62]);dp=np.concatenate([P1-pm,(P1-pm)*.62]);m=2*n;ph=np.arange(m)/n;amp=1-.38*(.5-.5*np.cos(np.pi*np.clip((ph-.8)/.4,0,1)))+.38*(.5-.5*np.cos(np.pi*np.clip((ph-1.8)/.4,0,1)))*0
    k=smooth5((np.arange(m)-(n-30))/60)*(1-smooth5((np.arange(m)-(m-30))/30));g=(1-.38*k)[:,None];dv=np.concatenate([dv[:n],dv[:n]])*g[...,None];dp=np.concatenate([dp[:n],dp[:n]])*g
    # sway of Idle (82_08), played over the whole loop
    q=np.linspace(0,len(IG)-1,m+1)[:-1];LI=LOC(IG);ii=np.round(q).astype(int);ds=Ro.from_matrix((tr(LI[0])[None]@LI[ii]).reshape(-1,3,3)).as_rotvec().reshape(m,-1,3);ds=gf(ds,6,axis=0,mode='wrap');ds[:,[i for i,b in enumerate(N) if 'Leg' in b or 'Foot' in b or 'Toes' in b]]=0
    L2=mean[None]@Ro.from_rotvec((dv+.55*ds).reshape(-1,3)).as_matrix().reshape(m,-1,3,3);G=GLO(L2);br=(1+.35*np.sin(2*np.pi*(np.arange(m)/m+.3)))*np.sin(2*np.pi*(np.arange(m)/m*3+.1))    # three short breaths per loop, none like the other
    G=overlay(G,[]);w_=np.arange(m);
    for b,a_ in(('Chest',-.5),('UpperChest',-1.1),('Neck',.6),('Head',.4)):
        for i in range(len(N)):
            j=i;c=[]
            while j>=0: c.append(N[j]);j=par[j]
            if b in c: G[:,i]=eu('x',a_*br)@G[:,i]
    PP=dp*[1,1,.8]+np.array([OFFI[0],OFFI[1],0.])+[0,0,GZ];return G,PP
GZ=.772;RLA=2.
def build_guard():
    G,P=Fight_Idle();n=len(G);G=np.concatenate([G,G[:1]]);P=np.concatenate([P,P[:1]]);G=face_fwd(G,GYAW);t_=np.arange(n+1)/n;fg=np.stack([sl(IL,FIST,lev(G0+.055*np.sin(2*np.pi*x)+.03*np.sin(6*np.pi*x+.0))) for x in t_]);fg[-1]=fg[0];G=helpersf(G,fg);G=guardarms(np.concatenate([G[:-1],G[:-1],G]),None)[n:2*n+1];G[-1]=G[0];G=helpersf(G,fg)
    pl={s:[(0,n,GM[s],GY[s])] for s in'LR'};G,_=PC.unclip(G,FK(G,P,P*0),rounds=6,lock=-1);G[-1]=G[0]
    G,tg,pw=feet(G,P,pl);G,P,_=floorfix(G,P,tg,pw);G=helpersf(G,fg);G[-1]=G[0];P[-1]=P[0]
    np.savez(PK+'src/GUARD.npz',G=G[0],P=P[0]);H=save(OUT+'Fight_Idle.npz',G,P,np.zeros((n+1,3)));print('guardia s',n/120,'rodillas',[kneeflex(G,F).round().min() for F in full.values()],'pelvis z',P[:,2].min().round(3),P[:,2].max().round(3))
GYAW=-20.
IB={s:IH[0][I[F+'Toes'],:2] for s,F in full.items()};IY={s:float(yawof(IG[0,I[F+'Foot']],F)) for s,F in full.items()}
def face_fwd(G,a): return Rz(np.full(len(G),np.radians(a)))[:,None]@G
def below(b):
    r=[]
    for i in range(len(N)):
        j=i
        while j>=0:
            if N[j]==b: r.append(i);break
            j=par[j]
    return r
SUB={b:below(b) for b in N}
def turn(G,b,R_):
    for i in SUB[b]: G[:,i]=R_@G[:,i]
    return G
def headyaw(G): f=np.einsum('nij,j->ni',G[:,I['Head']]@RR[I['Head']].T,np.array([0,-1.,0]));return np.arctan2(f[:,0],-f[:,1]),np.arcsin(f[:,2])
def gaze(G,yaw,pitch,w=1.,keep=.35):
    """the head looks at the rival: yaw / pitch in degrees, w 0..1 per frame, keep = how much of its own movement stays"""
    y,p=headyaw(G);n=len(G);w=np.broadcast_to(np.asarray(w,float),(n,));ym,pm=gf(y,20,mode='nearest'),gf(p,20,mode='nearest');dy=(np.radians(yaw)-ym-(1-keep)*(y-ym))*w;dp=(np.radians(pitch)-pm-(1-keep)*(p-pm))*w
    for b,k in(('Neck',.45),('Head',.55)): G=turn(G,b,Rz(dy*k))
    lat=np.stack([np.cos(np.full(n,np.radians(yaw))),np.sin(np.full(n,np.radians(yaw))),np.zeros(n)],-1)
    for b,k in(('Neck',.4),('Head',.6)): G=turn(G,b,eqrot(-lat,dp*k))
    # the neck does not turn more than 62 degrees against the chest
    f=np.einsum('nij,j->ni',G[:,I['UpperChest']]@RR[I['UpperChest']].T,np.array([0,-1.,0]));r=(headyaw(G)[0]-np.arctan2(f[:,0],-f[:,1])+np.pi)%(2*np.pi)-np.pi;M_=np.radians(62);ex=gf(np.sign(r)*np.maximum(np.abs(r)-M_,0),4,mode='nearest')
    for b,k in(('Neck',.45),('Head',.55)): G=turn(G,b,Rz(-ex*k))
    return G
def rollsmooth(G,sig=3.):
    """the roll of the forearm comes from two wrist markers and trembles: smoothed, the direction of the arm is not touched"""
    L=LOC(G)
    for F in full.values():
        i=I[F+'LowerArm'];r0=RR[par[i]].T@RR[i];q=Ro.from_matrix(r0.T@L[:,i]).as_quat();tw=np.unwrap(2*np.arctan2(q[:,1],q[:,3]));d=gf(tw,sig,mode='nearest')-tw;L[:,i]=L[:,i]@Ro.from_rotvec(np.outer(d,[0,1,0])).as_matrix()
        i=I[F+'Hand'];u,_,v=np.linalg.svd(gf(L[:,i],sig,axis=0,mode='nearest'));L[:,i]=u@v
    return GLO(L)
def guardarms(G,P):
    """scared, not a boxer: shoulders up to the ears, chest hollow, chin down, one hand higher than the other, elbows glued"""
    n=len(G);c=lambda v:np.full(n,float(v))
    G=turn(G,'Chest',Rz(np.radians(c(-7))));G=turn(G,'Spine',eu('x',c(-2.5)));G=turn(G,'UpperChest',eu('x',c(-4)));G=turn(G,'UpperChest',eu('y',c(1.6)))
    G=turn(G,'LeftShoulder',eu('y',c(-SHR[0])));G=turn(G,'RightShoulder',eu('y',c(SHR[1])))
    G=turn(G,'LeftShoulder',Rz(np.radians(c(-5))));G=turn(G,'RightShoulder',Rz(np.radians(c(4))))
    G=turn(G,'LeftUpperArm',eu('y',c(SHR[0]*.75)));G=turn(G,'RightUpperArm',eu('y',c(-SHR[1]*.7)))
    G=turn(G,'LeftUpperArm',eu('x',c(-13)));G=turn(G,'LeftLowerArm',eu('x',c(31)));G=turn(G,'LeftLowerArm',eu('y',c(12)));G=turn(G,'RightLowerArm',eu('x',c(RLA+19)));G=turn(G,'RightUpperArm',eu('x',c(1.)))
    G=turn(G,'LeftHand',eu('x',c(-7)));G=turn(G,'RightHand',eu('y',c(8)))
    return gaze(G,0,-7)
SHR=(9.,12.)
if __name__=='__main__':
    import p2_moves as M
    for k in sys.argv[1:]: print('##',k);(build_guard if k=='guard' else getattr(M,k))()
