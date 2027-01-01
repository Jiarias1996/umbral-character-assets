"""whole-body contact solver: keeps the captured orientation of every segment as close as it can while the SKIN rests on the floor:
nothing goes through it, the parts that bear weight touch it and do not slide on it, the corrections are smooth in time, the pinned frames are exact.
Gauss-Newton on the orientation of 22 bones + the pelvis, block-banded in time."""
from gp_lib import *
from scipy.linalg import solveh_banded
from scipy.ndimage import maximum_filter1d
DRV=['Hips','Spine','Chest','UpperChest','Neck','Head']+[F+b for F in('Left','Right') for b in('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes')];DI=[I[b] for b in DRV];K={b:i for i,b in enumerate(DRV)};ND=len(DRV);NV=3+3*ND
def _drv(i):
    while N[i] not in K: i=par[i]
    return K[N[i]]
MAPW=np.zeros((len(N),ND))
for i,b in enumerate(N):
    if b=='Root': MAPW[i,0]=1
    elif 'ElbowHelper' in b or 'KneeHelper' in b: p=_drv(i);MAPW[i,p]=.5;MAPW[i,p+1]=.5
    else: MAPW[i,_drv(i)]=1
WD=SW@MAPW;PAR=[-1]+[_drv(par[i]) for i in DI[1:]]
# ---- probes on the skin: farthest points of every part, more on hands, feet, head and back; the pony tail apart ----
def parts():
    dom=WD.argmax(1);hi=K['Head'];pony=(dom==hi)&(V[:,1]>hd('Head')[1]+.085);dens=dict(Head=26,Hips=34,Chest=22,UpperChest=34,Spine=12,Neck=6);out=[];lab=[]
    for j,b in enumerate(DRV):
        q=np.where((dom==j)&~pony)[0]
        if b=='Head': q=q[np.linalg.norm(V[q]-(hd('Head')+[0,-.01,.09]),axis=1)<.155]
        k=dens.get(b,26 if b.endswith(('Hand','Foot')) else 16);s=[q[V[q,2].argmin()]]
        d=np.linalg.norm(V[q]-V[s[0]],axis=1)
        while len(s)<min(k,len(q)): i=d.argmax();s.append(q[i]);d=np.minimum(d,np.linalg.norm(V[q]-V[q[i]],axis=1))
        out+=s;lab+=[j]*len(s)
    return np.array(out),np.array(lab),np.where(pony)[0]
PV,PL,PONY=parts()
# [probe, joint j, child c]: weight of the skin carried by the limb of c (the head of c moves when j turns)
chl={j:[c for c in range(ND) if PAR[c]==j] for j in range(ND)}
def below(c): return [c]+[x for y in chl[c] for x in below(y)]
def coe(pv):
    C_=np.zeros((len(pv),ND,ND))
    for j in range(ND):
        for c in chl[j]: C_[:,j,c]=WD[pv][:,below(c)].sum(1)
    return C_
COE=coe(PV)
def refine(G,H,k=6):
    """adds to the probes the vertices that still go through the floor"""
    global PV,PL,COE
    dom=WD.argmax(1);M=np.arange(len(V));zm=np.full(len(V),9.)
    for a in range(0,len(G),40): zm=np.minimum(zm,skin(G[a:a+40],H[a:a+40],M)[...,2].min(0))
    zm[PONY]=9;new=[]
    for j in range(ND):
        q=np.where((dom==j)&(zm<-.002))[0];q=q[np.argsort(zm[q])];s=[]
        for v in q:
            if len(s)>=k: break
            if v in PV: continue
            if all(np.linalg.norm(V[v]-V[x])>.02 for x in s): s.append(v)
        new+=s
    PV=np.r_[PV,new].astype(int);PL=np.r_[PL,dom[np.array(new,int)]].astype(int);COE=coe(PV);return len(new)
def skin(G,H,idx):
    w=SW[idx];M=G@tr(RR);return np.einsum('pb,nbij,pbj->npi',w,M,V[idx][:,None]-RH[None])+np.einsum('pb,nbi->npi',w,H) if len(idx)<600 else np.concatenate([skin(G,H,idx[i:i+500]) for i in range(0,len(idx),500)],1)
def fkd(Gd,P,fing):
    G=np.tile(np.eye(3),(len(P),len(N),1,1));G[:,DI]=Gd;G=helpers(G,fing);return G,FK(G,P,np.zeros((len(P),3)))
def skew(v): z=np.zeros(v.shape[:-1]);return np.stack([np.stack([z,-v[...,2],v[...,1]],-1),np.stack([v[...,2],z,-v[...,0]],-1),np.stack([-v[...,1],v[...,0],z],-1)],-2)
ROT=dict(Hips=.5,Spine=.5,Chest=.5,UpperChest=.5,Neck=.35,Head=.45,Shoulder=.5,UpperArm=.3,LowerArm=.3,Hand=.25,UpperLeg=.3,LowerLeg=.3,Foot=.45,Toes=.25)
CT=dict(Hips=('hips',.12,.19),Chest=('sp3',.14,.19),UpperChest=('neck',.12,.2),Head=('head',.13,.21));
for F,s in(('Left','L'),('Right','R')): CT.update({F+'LowerArm':(s+'fa',.07,.13),F+'Hand':(s+'hand',.06,.12),F+'UpperLeg':(s+'sh',.10,.16),F+'LowerLeg':(s+'sh',.10,.16),F+'Foot':(s+'ft',.105,.15),F+'Toes':(s+'toe',.045,.085)})
def speeds(J,rate=None,v0=.25,v1=.7):
    """1 where the joint is still: only still parts are held in place"""
    n=len(J['hips']);q=np.ones((n,ND))
    for b,(k,a,z) in CT.items():
        v=np.linalg.norm(np.gradient(gf(J[k],2,axis=0),axis=0),axis=1)*120;v=v if rate is None else v*rate;q[:,K[b]]=smooth5((v1-v)/(v1-v0))
    return q
def contacts(J,extra=None,ramp=3):
    n=len(J['hips']);c=np.zeros((n,ND))
    for b,(k,a,z) in CT.items(): c[:,K[b]]=smooth5((z-J[k][:,2])/(z-a))
    for b,f0,f1,v,*r in(extra or[]): e=(r or [10])[0];t=np.arange(n);w=smooth5((t-f0+e)/e)*smooth5((f1+e-t)/e);c[:,K[b]]=c[:,K[b]]*(1-w)+v*w
    return gf(c,ramp,axis=0,mode='nearest')
def solve(G0,P0,c,fing=None,pin0=2,pin1=2,it=18,wsm=14.,wz=1.,stick=6.,verbose=1,rot=1.,pen=30.,att=14.,free=None,limb=None,tgt=None,wpel=1.2,init=None,lam=1.5,cap=.2,cs=None):
    """G0 n,61,3,3 and P0 at 120 Hz; c contacts n,ND. returns G,H at 120 Hz"""
    n=len(G0);s=np.arange(0,n,2);odd=(n-1)%2
    if odd: s=np.r_[s,n-1]
    g0=G0[s][:,DI].copy();p0=P0[s].copy();cs=(c if cs is None else cs)[s];c=c[s];f=None if fing is None else fing[s];m=len(s);g=g0.copy();p=p0.copy();wr=np.array([ROT[b.replace('Left','').replace('Right','')] for b in DRV])*rot
    if free is not None: wr=wr[None]*np.ones((m,1))*free[s]     # per frame, per bone: how much the capture may be left
    else: wr=np.tile(wr,(m,1))
    pinw=np.zeros(m);pinw[:pin0]=1;pinw[m-pin1:]=1 if pin1 else 0
    if pin1==0: pinw[m:]=1
    bw=2*NV+NV-1
    if init is not None: g=init[0][s][:,DI].copy();p=init[1][s].copy()
    for k in range(it):
        G,H=fkd(g,p,f);Y=skin(G,H,PV);Hd=H[:,DI];A0=np.zeros((m,NV,NV));A1=np.zeros((m,NV,NV));B=np.zeros((m,NV))
        # jacobians m,probe,3,NV
        own=WD[PV];Jc=np.zeros((m,len(PV),3,NV),np.float32);Jc[...,:3]=np.eye(3)
        M=G[:,DI]@tr(RR[DI]);loc=np.einsum('njab,pjb->npja',M,V[PV][:,None]-RH[DI][None])
        v=np.einsum('pjc,njca->npja',COE,(Hd[:,None,:]-Hd[:,:,None]))+own[None,:,:,None]*loc
        Jc[...,3:]=np.moveaxis(-skew(v),2,3).reshape(m,len(PV),3,-1) if 0 else (-skew(v)).transpose(0,1,3,2,4).reshape(m,len(PV),3,-1)
        z=Y[...,2]
        def add(Jr,r,w):   # rows per frame: Jr m,q,NV  r m,q  w m,q
            Q=Jr*w[...,None];nonlocal_A=np.einsum('nqa,nqb->nab',Q,Q,optimize=True);return nonlocal_A,np.einsum('nqa,nq->na',Q,r*w,optimize=True)
        wn=np.where(z<.001,pen,0.);a,b_=add(Jc[:,:,2],z-.0005,wn);A0+=a;B+=b_
        for j in range(ND):
            if c[:,j].max()<.02: continue
            q=PL==j;zz=z[:,q];om=np.exp(-(zz-zz.min(1,keepdims=True))/.006);om/=om.sum(1,keepdims=True);Jr=np.einsum('np,npa->na',om,Jc[:,q,2])[:,None];r=(om*zz).sum(1,keepdims=True)-.0005;r=np.sign(r)*np.minimum(np.abs(r),.05);a,b_=add(Jr,r,att*c[:,j:j+1]);A0+=a;B+=b_
        # no sliding
        cp=cs[:,PL];w=stick*np.sqrt(np.minimum(cp[1:],cp[:-1]))*np.exp(-np.maximum((z[1:]+z[:-1])/2,0)/.006);w[w<.05*stick]=0;dY=(Y[1:]-Y[:-1])[...,:2]
        for ax in(0,1):
            Ja=Jc[1:,:,ax]*w[...,None];Jb=Jc[:-1,:,ax]*w[...,None];r=dY[...,ax]*w
            A0[1:]+=np.einsum('nqa,nqb->nab',Ja,Ja,optimize=True);A0[:-1]+=np.einsum('nqa,nqb->nab',Jb,Jb,optimize=True);A1[:-1]-=np.einsum('nqa,nqb->nab',Jb,Ja,optimize=True);B[1:]+=np.einsum('nqa,nq->na',Ja,r);B[:-1]-=np.einsum('nqa,nq->na',Jb,r)
        if tgt is not None:   # extra point targets: (bone, frames mask weight m120, position n,3)
            for bn,wt,pos in tgt:
                j=K[bn];path=[];x=PAR[j];cc=j;Jr=np.zeros((m,3,NV));Jr[:,:,:3]=np.eye(3)
                while x>=0: Jr[:,:,3+3*x:6+3*x]=-skew(Hd[:,cc]-Hd[:,x]);cc=x;x=PAR[x]
                a,b_=add(Jr,Hd[:,j]-pos[s],np.tile(wt[s][:,None],(1,3)));A0+=a;B+=b_
        # stay near the capture
        D=Ro.from_matrix((g@tr(g0)).reshape(-1,3,3)).as_rotvec().reshape(m,ND,3);dp=p-p0;x=np.c_[dp,D.reshape(m,-1)];wd=np.c_[np.full((m,2),wpel),np.full((m,1),wz*wpel),np.repeat(wr,3,1)]
        wd=np.maximum(wd,pinw[:,None]*2000);ii=np.arange(NV);A0[:,ii,ii]+=wd**2;B+=wd**2*x
        # hinges: knees and elbows only change their bend
        for F in('Left','Right'):
            for u_,l_ in((F+'UpperArm',F+'LowerArm'),(F+'UpperLeg',F+'LowerLeg')):
                u,l=K[u_],K[l_];h=g[:,u,:,0];Pn=(np.eye(3)-h[:,:,None]*h[:,None,:])*2.;r=np.einsum('nab,nb->na',Pn,D[:,l]-D[:,u]);a_,b2=slice(3+3*u,6+3*u),slice(3+3*l,6+3*l);PP=tr(Pn)@Pn;pr=np.einsum('nba,nb->na',Pn,r)
                A0[:,a_,a_]+=PP;A0[:,b2,b2]+=PP;A0[:,a_,b2]-=PP;A0[:,b2,a_]-=PP;B[:,b2]+=pr;B[:,a_]-=pr
                bend=np.arccos(np.clip((g[:,u,:,1]*g[:,l,:,1]).sum(1),-1,1));sg=np.sign((np.cross(g[:,u,:,1],g[:,l,:,1])*h).sum(1));bd=bend*sg*(1 if 'Arm' in u_ else -1);need=np.minimum(bd-np.radians(6),0);w_=np.where(need<0,3.,0);hh=h*(1 if 'Arm' in u_ else -1)
                Jr=np.zeros((m,1,NV));Jr[:,0,b2]=hh;Jr[:,0,a_]=-hh;a,b_=add(Jr,need[:,None],w_[:,None]);A0+=a;B+=b_
        # smooth corrections
        sm=wsm*np.r_[np.full(3,2.),np.ones(NV-3)*.55];A2=np.zeros((m,NV));d2=(x[2:]-2*x[1:-1]+x[:-2])*sm**2;e=sm**2
        for o_,w_ in((0,1),(1,-2),(2,1)): B[o_:m-2+o_]+=w_*d2;A0[o_:m-2+o_,ii,ii]+=w_*w_*e
        A1[:m-2,ii,ii]+=-2*e;A1[1:m-1,ii,ii]+=-2*e;A2[:m-2]+=e
        # banded solve (upper form)
        ab=np.zeros((bw+1,m*NV))
        for a_ in range(NV):
            for o_ in range(NV-a_): ab[bw-o_,a_+o_::NV][:m]=A0[:,a_,a_+o_]
            ab_=None
            for b2 in range(NV): o_=NV+b2-a_;ab[bw-o_,NV+b2::NV][:m-1]=A1[:m-1,a_,b2]
            ab[bw-2*NV,2*NV+a_::NV][:m-2]=A2[:m-2,a_]
        ab[bw]+=lam;dx=solveh_banded(ab,-B.ravel(),overwrite_ab=True,check_finite=False).reshape(m,NV);mxs=np.abs(dx).max(1);dx*=np.minimum(1,cap/np.maximum(maximum_filter1d(mxs,9),1e-9))[:,None]
        p=p+dx[:,:3];g=Ro.from_rotvec(dx[:,3:].reshape(-1,3)).as_matrix().reshape(m,ND,3,3)@g
        if verbose and k in(0,it-1): print(f'  it {k} entra {-z.min()*1000:.1f} mm paso {np.abs(dx).max():.4f}')
    # back to 120 Hz: the correction is interpolated, the capture keeps its own frames
    D=Ro.from_matrix((g@tr(g0)).reshape(-1,3,3)).as_rotvec().reshape(m,ND,3);from scipy.interpolate import CubicSpline
    t=np.arange(n);D=CubicSpline(s,D.reshape(m,-1))(t).reshape(-1,3);gg=Ro.from_rotvec(D).as_matrix().reshape(n,ND,3,3)@G0[:,DI];P=P0+CubicSpline(s,p-p0)(t);return fkd(gg,P,fing)
def full_solve(G0,P0,c,rounds=(11,5,4),**kw):
    G=H=None;init=None
    # the capture fell on a mat: lift the trunk that sank in it before solving
    Y=skin(G0,FK(G0,P0,np.zeros((len(P0),3))),PV)[...,2];from scipy.ndimage import maximum_filter1d
    lf=np.maximum(-Y[:,PL<4].min(1),0);lf=gf(maximum_filter1d(lf,5),3);P0=P0+np.c_[lf*0,lf*0,lf];print('  levanta cm',round(float(lf.max()*100),1))
    for r,k in enumerate(rounds):
        G,H=solve(G0,P0,c,it=k,init=init,**kw);init=(G,H[:,1])
        if r<len(rounds)-1: print('  sondas nuevas',refine(G,H))
    return G,H
def report(nm,G,H,c=None,cs=None):
    """lowest skin per part (all vertices), float of the parts in contact, slide"""
    dom=WD.argmax(1);lo=[];M=np.arange(len(V));al=[]
    for a in range(0,len(G),40): al.append(skin(G[a:a+40],H[a:a+40],M)[...,2])
    z=np.concatenate(al);pony=np.zeros(len(V),bool);pony[PONY]=1;o={}
    for j,b in enumerate(DRV): q=(dom==j)&~pony;o[b]=z[:,q].min(1)
    print(nm,'entra piso mm',{b:round(float(-v.min()*1000),1) for b,v in o.items() if v.min()<-.002},'cola',round(float(-z[:,pony].min()*1000)))
    if c is not None:
        print('   flota mm (contacto>.95)',{b:round(float(np.percentile(v[c[:,K[b]]>.95],95)*1000),1) for b,v in o.items() if (c[:,K[b]]>.95).sum()>5 and np.percentile(v[c[:,K[b]]>.95],95)>.004})
        Y=skin(G,H,PV);cp=(c if cs is None else cs)[:,PL];k=(np.minimum(cp[1:],cp[:-1])>.95)&(np.maximum(Y[1:,:,2],Y[:-1,:,2])<.004);d=np.linalg.norm(np.diff(Y[...,:2],axis=0),axis=2)*1000*k
        print('   desliza mm/cuadro max',{DRV[j]:(round(float(d[:,PL==j].max()),1),int(d[:,PL==j].max(1).argmax())) for j in range(ND) if d[:,PL==j].max()>1.5})
    return o
