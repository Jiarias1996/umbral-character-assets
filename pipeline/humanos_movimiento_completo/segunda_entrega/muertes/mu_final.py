"""simulated fall -> clean clip: joins the captured start, calms the end, root path, measurements on the real mesh"""
from mu_est import *
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d
VS=np.random.default_rng(7).choice(len(V),5000,replace=False)
DOM=SW.argmax(1);ISH=np.isin(DOM,[I['Head']]);HAIR=ISH&((V[:,1]>RH[I['Head']][1]+.085)|(np.abs(V[:,0])>.105))
def skin_(G,H,ix):
    M=G@tr(RR);t=H-np.einsum('nbij,bj->nbi',M,RH);A=np.concatenate([M,t[...,None]],3).reshape(len(G),len(N),12);B=np.einsum('pb,nbk->npk',SW[ix],A,optimize=True).reshape(len(G),len(ix),3,4);return np.einsum('npij,pj->npi',B[...,:3],V[ix])+B[...,3]
def quatfix(q): s=np.sign((q[1:]*q[:-1]).sum(-1));s[s==0]=1;q=q.copy();q[1:]*=np.cumprod(s,0)[...,None];return q
def smoothL(L,sg,w):
    """low-pass of the local rotations, weight w(n) 0..1"""
    n,b=L.shape[:2];q=quatfix(Ro.from_matrix(L.reshape(-1,3,3)).as_quat().reshape(n,b,4));f=gf(q,sg,axis=0,mode='nearest');q=q*(1-w[:,None,None])+f*w[:,None,None];return Ro.from_quat((q/np.linalg.norm(q,axis=-1,keepdims=True)).reshape(-1,4)).as_matrix().reshape(n,b,3,3)
def rootp(P,o0,o1,sig=15):
    n=len(P);q=P*[1,1,0];r=gf(q,sig,axis=0,mode='nearest');t=np.linspace(0,1,n)[:,None];w=smooth5(t);e0,e1=q[0]-o0,q[-1]-o1;r=r+(e0-r[0])*(1-w)+(e1-r[-1])*w;return r-e0
def final(G,H,sp,GG,PP,quiet=.55,hold=.25):
    """G,H captured clip; GG,PP result. returns G,H (61 bones), info"""
    T0=sp['T0'];n=len(GG);L=LOC(GG);R0=LOC(G[T0:T0+1])[0]
    # what the hinges of the simulated body could not hold at the hand-over fades in 16 frames
    d=Ro.from_matrix(tr(L[T0])@R0).as_rotvec();k=np.arange(n)-T0;w=np.where(k>=0,1-smooth5(k/16),0);L=L@Ro.from_rotvec((w[:,None,None]*d[None]).reshape(-1,3)).as_matrix().reshape(L.shape)
    L[:T0]=LOC(G[:T0]);f=LOC(G[:T0+1])
    sw=smooth5((np.arange(n)-T0+2)/6);L=smoothL(L,1.3,sw);P=PP.copy();P=P*(1-sw[:,None])+gf(P,1.1,axis=0,mode='nearest')*sw[:,None]
    Hh=FK(GLO(L),P,P*0);sp_=np.linalg.norm(np.gradient(gf(Hh[:,DI],2,axis=0),axis=0),axis=2).max(1)*120
    q=np.where(sp_>.10)[0];ts=min(q[-1]+1 if len(q) else n-1,n-1)        # last frame with something moving faster than 10 cm/s
    e=min(ts+int(quiet*120),n-1);L,P=L[:e+1],P[:e+1];a=max(ts-int(.25*120),T0);w=smooth5((np.arange(e+1)-a)/max(e-int(hold*120)-a,20))
    Lf=L[-1:];P=P*(1-w[:,None])+P[-1]*w[:,None];L=sl(L,np.broadcast_to(Lf,L.shape).copy(),w[:,None])
    return GLO(L),P,ts
def fing(G,T0,abre=0.):
    L=LOC(G);n=len(G);w=smooth5((np.arange(n)-T0)/30)[:,None]
    for F in full.values(): q=[i for i in FING if N[i].startswith(F)];T=IL[q].copy();L[:,q]=sl(L[:,q],np.broadcast_to(T,L[:,q].shape).copy(),w)
    return helpers(GLO(L),L)
def piso_(G,H,step=4):
    """lowest point of the real mesh per region and frame, hair apart"""
    fr=np.unique(np.r_[np.arange(0,len(G),step),len(G)-1]);ix=np.where(~HAIR)[0];zz=np.concatenate([skin_(G[fr[a:a+20]],H[fr[a:a+20]],ix)[...,2] for a in range(0,len(fr),20)]);return fr,zz,ix
REG=lambda b:np.isin(DOM,[I[x] for x in b])
def medir(G,H):
    fr,zz,ix=piso_(G,H,6);o=dict(hunde=round(float(-zz.min()*1000),1));d=DOM[ix];end=zz[-1];o['hunde_fin']=round(float(-end.min()*1000),1);i,j=np.unravel_index(zz.argmin(),zz.shape);o['donde']=(int(fr[i]),N[d[j]])
    for nm,b in(('cabeza',['Head']),('pecho',['Chest','UpperChest','LeftShoulder','RightShoulder']),('cadera',['Hips','Spine','LeftUpperLeg','RightUpperLeg']),('pieI',['LeftFoot','LeftToes']),('pieD',['RightFoot','RightToes']),('manoI',[x for x in N if x.startswith('Left') and any(k in x for k in('Hand','Thumb','Index','Middle','Ring','Little'))]),('manoD',[x for x in N if x.startswith('Right') and any(k in x for k in('Hand','Thumb','Index','Middle','Ring','Little'))])): o['z_'+nm]=round(float(end[np.isin(d,[I[x] for x in b])].min()*1000))
    return o
KEYS=['Head','UpperChest','LeftLowerArm','RightLowerArm','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot']
def forma(G,H,f=-1):
    """final shape: key joints seen from the pelvis, turned to the heading of the spine (or of the pelvis axis)"""
    k=H[f,[I[b] for b in KEYS]]-H[f,1];v=H[f,I['Neck']]-H[f,1];a=np.arctan2(v[0],-v[1]);c,s=np.cos(-a),np.sin(-a);return (k@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T)
def hito(H,T0):
    """instants: pelvis and head reach the floor, trunk down"""
    z=H[:,1,2];zf=z[-1];hz=H[:,I['Head'],2];a=np.where(z<max(zf+.05,.30))[0];h=np.where(hz<max(hz[-1]+.05,.28))[0];return (int(a[0]) if len(a) else -1,int(h[0]) if len(h) else -1)
LIMB={}
for F in full.values():
    LIMB[F+'Leg']=(F+'UpperLeg',F+'LowerLeg',F+'Foot',[F+'Foot',F+'Toes'],[F+'KneeHelper'])
    LIMB[F+'Arm']=(F+'UpperArm',F+'LowerArm',F+'Hand',[F+'Hand']+[N[i] for i in FING if N[i].startswith(F)],[F+'ElbowHelper',F+'LowerArmTwist'])
LV={}
for k,(a,b,c,ds,_) in LIMB.items(): q=np.where(np.isin(DOM,[I[x] for x in ds]))[0];q=q[np.argsort(V[q,2])] if 'Leg' in k else q;LV[k]=q[:700] if 'Leg' in k else q[::max(len(q)//450,1)]
MV={}
for k,(a,b,c,ds,_) in LIMB.items():
    q=np.where(np.isin(DOM,[I[b]]+[I[x] for x in(a.replace('UpperLeg','KneeHelper').replace('UpperArm','ElbowHelper'),)]))[0];dd=np.linalg.norm(V[q]-RH[I[b]],axis=1);q=q[dd<(.15 if 'Leg' in k else .12)];MV[k]=q[::max(len(q)//260,1)]
def codos(G,P,tol=.004,ends=(1,1)):
    """elbows and knees that go through the floor: the upper bone turns until they are out, the hand or foot stays where it was as far as it can"""
    n=len(G);G=G.copy();mx=0
    for k,(a,b,c,ds,hp) in LIMB.items():
        ia,ib,ic=I[a],I[b],I[c];H=FK(G,P,P*0);z=np.concatenate([skin_(G[x:x+40],H[x:x+40],MV[k])[...,2].min(1) for x in range(0,n,40)]);d=np.maximum(-tol-z,0);mx=max(mx,d.max())
        if d.max()<.001: continue
        d=gf(maximum_filter1d(d,7),2.,mode='nearest');e=np.ones(n)
        if ends[0]: e=np.minimum(e,np.arange(n)/5.)
        if ends[1]: e=np.minimum(e,np.arange(n)[::-1]/5.)
        d=d*e;A,B,C=H[:,ia],H[:,ib],H[:,ic];la=np.linalg.norm(B-A,axis=1);v=B-A;zz=np.clip(v[:,2]+d,-la*.999,la*.999);hz=v[:,:2];hl=np.linalg.norm(hz,axis=1,keepdims=True);hz=hz/np.maximum(hl,1e-3);B2=A+np.c_[hz*np.sqrt(la**2-zz**2)[:,None],zz];lb=np.linalg.norm(C-B,axis=1);C2=B2+unit(C-B2)*lb[:,None]
        def turn(p,q): p,q=unit(p),unit(q);ax=np.cross(p,q);s=np.linalg.norm(ax,axis=1);an=np.arctan2(s,(p*q).sum(1));return Ro.from_rotvec(ax/np.maximum(s,1e-9)[:,None]*an[:,None]).as_matrix()
        m=d>1e-5;R1,R2=turn(B-A,B2-A),turn(C-B,C2-B2);R1[~m]=np.eye(3);R2[~m]=np.eye(3);G[:,ia]=R1@G[:,ia];G[:,ib]=R2@G[:,ib]
        for h in hp: G[:,I[h]]=sl(R1,R2,np.full(n,.5) if 'Helper' in h else np.ones(n))@G[:,I[h]]
    return G,mx
def apoya(G,P,tol=.0025,rounds=2,keep0=True,ends=(1,1)):
    """feet and hands that go through the floor on the real mesh are lifted by bending knee or elbow; nothing else moves"""
    n=len(G);G=G.copy();rep={}
    for _ in range(2): G,mc=codos(G,P,ends=ends)
    for k,(a,b,c,ds,hp) in LIMB.items():
        ia,ib,ic=I[a],I[b],I[c]
        for r in range(rounds):
            H=FK(G,P,P*0);z=np.concatenate([skin_(G[x:x+40],H[x:x+40],LV[k])[...,2].min(1) for x in range(0,n,40)]);d=np.maximum(-tol-z,0)
            if r==0: rep[k]=round(float(d.max()*1000),1)
            if d.max()<.0008: break
            d=np.maximum(gf(maximum_filter1d(d,5),1.6,mode='nearest'),d*.0);e=np.ones(n)
            if ends[0]: e=np.minimum(e,np.arange(n)/5.)
            if ends[1]: e=np.minimum(e,np.arange(n)[::-1]/5.)
            d=d*e;A,B,C=H[:,ia],H[:,ib],H[:,ic];T=C+np.c_[d*0,d*0,d];la=np.linalg.norm(B-A,axis=1);lb=np.linalg.norm(C-B,axis=1);v=T-A;D=np.linalg.norm(v,axis=1);D2=np.clip(D,np.abs(la-lb)+.01,(la+lb)*.9995);u=v/D[:,None]
            po=B-A-((B-A)*u).sum(1,keepdims=True)*u;po2=G[:,ia,:,0];alt=np.cross(po2,u);alt*=np.sign((alt*po).sum(1,keepdims=True)+1e-9);nn=np.linalg.norm(po,axis=1,keepdims=True);w=smooth5((nn-.004)/.012);po=unit(unit(po+1e-9)*w+unit(alt)*(1-w));po=unit(po-(po*u).sum(1,keepdims=True)*u)
            x=(la**2-lb**2+D2**2)/(2*D2);h_=np.sqrt(np.maximum(la**2-x**2,0));B2=A+u*x[:,None]+po*h_[:,None];C2=A+u*D2[:,None]
            def turn(p,q): # shortest rotation taking p to q
                p,q=unit(p),unit(q);ax=np.cross(p,q);s=np.linalg.norm(ax,axis=1);an=np.arctan2(s,(p*q).sum(1));return Ro.from_rotvec(ax/np.maximum(s,1e-9)[:,None]*an[:,None]).as_matrix()
            m=d>1e-5;R1,R2=turn(B-A,B2-A),turn(C-B,C2-B2);R1[~m]=np.eye(3);R2[~m]=np.eye(3);tw=None
            G[:,ia]=R1@G[:,ia];G[:,ib]=R2@G[:,ib]
            for h in hp: G[:,I[h]]=sl(R1,R2,np.full(n,.5) if 'Helper' in h else np.ones(n))@G[:,I[h]]
    return G,P,rep
