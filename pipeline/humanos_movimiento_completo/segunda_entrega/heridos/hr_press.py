"""hands that really press: on the mesh of EACH body a point of the clothes is chosen (flank, belly, the other arm, the thigh), the palm is laid on it, the fingers close until they
touch, and from then on the hand goes stuck to that piece of cloth, frame by frame; the elbow takes the swing that leaves the arm outside the body.   used by hr_persona.py"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *
from mathutils import Vector;from mathutils.bvhtree import BVHTree
FN=('Thumb','Index','Middle','Ring','Little');SEGS={'Thumb':('Metacarpal','Proximal','Distal')}
def segs(f): return SEGS.get(f,('Proximal','Intermediate','Distal'))
class Press:
    def __init__(s,T):
        s.T=T;r=np.load(T.path);s.tri=r['tri'];W=r['W'];s.W=W/np.maximum(W.sum(1,keepdims=True),1e-9);s.V=r['v'];N=T.N;I=T.I;ix=lambda f:[i for i,n in enumerate(N) if f(n)]
        s.armw={k:s.W[:,ix(lambda n:n.startswith(F) and any(x in n for x in('UpperArm','LowerArm','Elbow','Hand')+FN))].sum(1) for k,F in FULL.items()};s.handv={};s.finv={};s.palm={};s.forev={}
        for k,F in FULL.items():
            h=I[F+'Hand'];m=I[F+'MiddleProximal'];hw=s.W[:,[h]+[I[F+f+segs(f)[0]] for f in FN[1:]]].sum(1);a=s.W[:,ix(lambda n:n.startswith(F) and any(x in n for x in('Hand',)+FN))].sum(1)
            s.handv[k]=np.where(a>.8)[0];s.forev[k]=np.where(s.W[:,ix(lambda n:n.startswith(F) and ('LowerArm' in n))].sum(1)>.9)[0][::3];s.finv[k]={f:np.where(s.W[:,ix(lambda n:n.startswith(F) and f in n)].sum(1)>.75)[0] for f in FN}
            o,q=T.RH[h],T.RH[m];f=unit(q-o);pn=np.array([0,0,-1.]);pn=unit(pn-(pn@f)*f);v=s.V[hw>.6]-(o+(q-o)*.62);t=v-np.outer(v@pn,pn);near=np.linalg.norm(t,axis=1)<.028;ht=np.percentile(v[near]@pn,92) if near.sum()>4 else .018;R=T.RR[h];s.palm[k]=dict(f=R.T@f,pn=R.T@pn,c=R.T@((q-o)*.62+pn*ht),ht=ht)
            s.pv=getattr(s,'pv',{});s.pv[k]=np.where(hw>.6)[0][(s.V[hw>.6]-(o+(q-o)*.62))@pn>.45*ht];s.tipv=getattr(s,'tipv',{});s.tipv[k]={f:np.where(s.W[:,[I[F+f+g] for g in segs(f)[1:]]].sum(1)>.8)[0] for f in FN}
    def skin(s,G,H,vs=slice(None)):
        T=s.T;M=np.einsum('bij,bkj->bik',G,T.RR);t=H-np.einsum('bij,bj->bi',M,T.RH);w,v=s.W[vs],s.V[vs];return np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',w,M),v)+w@t
    def tree(s,P,excl):   # mesh without the arms in excl
        k=np.ones(len(P),bool)
        for a in excl: k&=s.armw[a]<.25
        t=s.tri[k[s.tri].all(1)];return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in t]),t
    def sd(s,tr_,X,mx=.25):
        """signed distance (+ outside) with the normal of the nearest face"""
        o=np.full(len(X),mx)
        for i,x in enumerate(X):
            l,nn,_,d=tr_.find_nearest(Vector(x),mx)
            if l is not None: o[i]=d*(1 if (Vector(x)-l).dot(nn)>=0 else -1)
        return o
    def find(s,G,H,sp,k,tr_,tl,P):
        T=s.T;I=T.I;sg=SG[k];C=G[I['UpperChest']]@T.RR[I['UpperChest']].T
        if sp['on']=='trunk':
            z=T.RH[I['Hips']][2]+(T.RH[I['Neck']][2]-T.RH[I['Hips']][2])*sp['z'];a=np.radians(sp['a']);y=np.interp(z,T.zc,T.yc);c=np.array([0,y,z]);d=np.array([np.sin(a),-np.cos(a),0]);q=T.fromtrunk(G[None],H[None],np.stack([c,c+d*.55])[None])[0];c,q=q
        elif sp['on']=='head':
            i=I['Head'];M=G[i]@T.RR[i].T;a,e=np.radians(sp['a']),np.radians(sp['e']);c=H[i]+M@(T.hcen-T.RH[i]);q=c+M@np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])*.45
        else:
            if sp['on']=='arm': F=FULL[sp['s']];b=sp['b'];e={'UpperArm':'LowerArm','LowerArm':'Hand'}[b];dd=sp.get('dir',(0,-1.,-.25) if b=='LowerArm' else (SG[sp['s']]*.55,-1.,.1))
            else: F=FULL[sp['s']];b,e='UpperLeg','LowerLeg';dd=sp.get('dir',(SG[sp['s']]*.35,-1.,0))
            a,z=H[I[F+b]],H[I[F+e]];c=a+(z-a)*sp['t'];ax=unit(z-a);d=(C if sp['on']=='arm' else G[I['Hips']]@T.RR[I['Hips']].T)@np.array(dd,float);d=unit(d-(d@ax)*ax);q=c+d*.4
        l,nn,fi,ds=tr_.ray_cast(Vector(q),Vector(unit(c-q)),.6)
        if l is None: l,nn,fi,ds=tr_.find_nearest(Vector(c+(q-c)*.3))
        l=np.array(l);d=unit(q-c);vi=tl[fi];B=np.stack([P[vi[1]]-P[vi[0]],P[vi[2]]-P[vi[0]]],1);uv=np.linalg.lstsq(B,l-P[vi[0]],rcond=None)[0];x0=s.V[vi[0]]+np.stack([s.V[vi[1]]-s.V[vi[0]],s.V[vi[2]]-s.V[vi[0]]],1)@uv
        # normal of the cloth under a whole palm, not of one fold
        cen=P[tl].mean(1);nr=np.cross(P[tl[:,1]]-P[tl[:,0]],P[tl[:,2]]-P[tl[:,0]]);w=np.exp(-(np.linalg.norm(cen-l,axis=1)/.04)**2);w=w*((nr@d)>0);nv=unit((nr*w[:,None]).sum(0));nv=unit(nv+.35*d)
        vw=np.exp(-(np.linalg.norm(s.V-x0,axis=1)/.035)**2);ok=np.zeros(len(P),bool);ok[np.unique(tl)]=1;vw=vw*ok;bw=vw@s.W;bw[bw<.03*bw.sum()]=0;bw/=bw.sum();return l,nv,x0,bw
    def attach(s,G,H,x0,bw):
        T=s.T;b=np.where(bw>0)[0];M=np.einsum('nbij,bkj->nbik',G[:,b],T.RR[b]);p=sum(bw[i]*(mc(M[:,j],x0-T.RH[i])+H[:,i]) for j,i in enumerate(b));U,_,Vt=np.linalg.svd(np.einsum('b,nbij->nij',bw[b],M));return U@Vt,p
    def ik(s,k,S_,Wt,pole,w=1.):
        a,b=s.T.UA[k],s.T.FA[k];d=Wt-S_;D=np.linalg.norm(d,axis=-1);m=(a+b)*.992;D2=np.where(D>m*.97,m*.97+m*.03*np.tanh((D-m*.97)/(m*.03)),D);D2=np.maximum(D2,abs(a-b)+.03);D2=D2*w+np.minimum(D,(a+b)*.99995)*(1-w);e=unit(d);x=(a*a-b*b+D2*D2)/(2*D2);h=np.sqrt(np.maximum(a*a-x*x,0));q=unit(pole-(pole*e).sum(-1,keepdims=True)*e);E=S_+e*x[...,None]+q*h[...,None];return E,S_+e*D2[...,None],D/(a+b)
    def frames(s,k,S_,E,Wr,sgn):
        X=unit(np.cross(E-S_,Wr-E))*sgn
        def fr(y): y=unit(y);x=unit(X-(X*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
        return fr(E-S_),fr(Wr-E)
    def setarm(s,G,H,k,Gu,Gl,Gh,fin):
        """writes arm k (upper, lower, hand rotations and finger flexions or rotations) and moves the joints"""
        T=s.T;I=T.I;F=FULL[k];G[:,I[F+'UpperArm']]=Gu;G[:,I[F+'LowerArm']]=Gl;G[:,I[F+'Hand']]=Gh
        for f in FN:
            for g in segs(f): i=I[F+f+g];G[:,i]=G[:,T.par[i]]@fin[i]
        h1=I[F+'Hand'];nm='WeaponSocket_'+k;G[:,I[nm]]=Gh@(T.RR[h1].T@T.RR[I[nm]]);b=F+'LowerArmTwist';rl=tr(Gl@(T.RR[I[F+'LowerArm']].T@T.RR[h1]))@Gh;qt=Ro.from_matrix(rl).as_quat();tw=2*np.degrees(np.arctan2(qt[:,1],qt[:,3]));tw=(tw+180)%360-180;G[:,I[b]]=Gl@ax(tw*.6,(0,1,0))@(T.RR[I[F+'LowerArm']].T@T.RR[I[b]]);G[:,I[F+'ElbowHelper']]=slerp(Gu,Gl,.5)
        return T.fk(G,H[:,0],H[:,1])
    def flexloc(s,k,f,a,thumb=0):
        T=s.T;I=T.I;F=FULL[k];o={}
        for g,q in zip(segs(f),(1.,.95,.65) if f!='Thumb' else (.25,.8,.9)): i=I[F+f+g];o[i]=T.RR[T.par[i]].T@T.RR[i]@Ro.from_euler('xz',[-a*q,thumb if g=='Metacarpal' else 0],degrees=True).as_matrix()
        return o
    def calibrate(s,k,sp,G,H,excl,others):
        """G,H: a few frames of this person (0 = standing hurt). others: arms not to be counted as surface"""
        T=s.T;I=T.I;F=FULL[k];g,h=G[0],H[0];P=s.skin(g,h);tr_,tl=s.tree(P,excl);l,nv,x0,bw=s.find(g,h,sp,k,tr_,tl,P);pm=s.palm[k];iS=I[F+'UpperArm'];sg=SG[k];C=G[:,I['UpperChest']]@T.RR[I['UpperChest']].T;Q,p=s.attach(G,H,x0,bw);iSh=I[F+'Shoulder'];out={}
        sgn=s.sgn(G,H,k)
        # the shoulder goes with the arm: up to 16 degrees towards what it has to reach
        def shoulder(x):
            G2=G.copy();Rr=C@rv(np.tile([0,0,-sg*x],(len(G),1)))@tr(C) if 1 else 0;G2[:,iSh]=Rr@G[:,iSh];H2=T.fk(G2,H[:,0],H[:,1]);return G2,H2
        best=None;TR=[s.tree(s.skin(G[q_],H[q_]),excl)[0] for q_ in range(len(G))]
        for xs in sp.get('clav',(0,8,16)):
            G2,H2=shoulder(xs);S_=H2[:,iS]
            for ph,yb in [(np.radians(a_),y_) for a_ in np.arange(-60,111,10) for y_ in sp.get('yb',(.35,-.3,-1.))]:
                # elbow: down and out, turned ph about the line shoulder-wrist (+ = up and out)
                pole_l=np.array([sg*np.sin(.5+ph*.9),yb,-np.cos(.5+ph*.9)]);pole=mc(C,pole_l)
                fd=None;Wl=None
                for it in range(7):
                    if it==0: wr=p[0]+.05*nv
                    E,We,re=s.ik(k,S_[:1],wr[None],pole[:1]);fa=unit(We[0]-E[0]);t_=fa-(fa@nv)*nv;want=np.array(sp['fd'],float) if 'fd' in sp else None
                    t_=t_+.15*mc(C[:1],np.array([-sg,0,-.35]))[0];t_=t_-(t_@nv)*nv;fd=unit(t_)
                    if want is not None: w2=C[0]@want;w2=unit(w2-(w2@nv)*nv);fd=unit(fd*(1-sp.get('fw',.5))+w2*sp.get('fw',.5))
                    R=np.stack([fd,-nv,np.cross(fd,-nv)],1)@np.stack([pm['f'],pm['pn'],np.cross(pm['f'],pm['pn'])],1).T;wr=p[0]+nv*(.002 if not sp.get('sling') else .008)-R@pm['c']
                Rl=Q[0].T@R;ol=Q[0].T@(wr-p[0]);Rt=Q@Rl;Wt=p+mc(Q,ol);E,We,re=s.ik(k,S_,Wt,pole);Gu,Gl=s.frames(k,S_,E,We,sgn)
                rd=T.rad[k];pen=0.;far=0.
                for q_ in range(len(G)):
                    X=np.stack([S_[q_]*.45+E[q_]*.55,S_[q_]*.2+E[q_]*.8,E[q_],E[q_]*.67+We[q_]*.33,E[q_]*.35+We[q_]*.65]);sdv=s.sd(TR[q_],X,.3)-np.array([rd['ua'],rd['ua'],rd['el'],rd['f1'],rd['f2']])*.92;pen=max(pen,-sdv.min());far+=max(sdv[3],0)/len(G)
                # wrist: bend and roll of the hand against the forearm
                rl=np.einsum('nji,njk->nik',Gl@(T.RR[I[F+'LowerArm']].T@T.RR[I[F+'Hand']]),Rt);q_=Ro.from_matrix(rl).as_quat();tw=np.degrees(2*np.arctan2(q_[:,1],q_[:,3]));tw=(tw+180)%360-180;hy=Gl[:,:,1];bend=np.degrees(np.arccos(np.clip((mc(Rt,pm['f'])*hy).sum(1),-1,1)));pol=np.degrees(ph)
                co=max(pen*1000-4,0)*1.1+far*60+np.maximum(re-.96,0).max()*900+np.maximum(bend-35,0).max()*.9+bend.max()*.08+np.maximum(abs(tw)-75,0).max()*.7+abs(tw).max()*.03+abs(pol-sp.get('codo',8))*.16+np.maximum(pol-45,0)*sp.get('pcodo',.6)+xs*.12+(.35-yb)*1.2
                if best is None or co<best[0]: best=(co,xs,pole_l,Rl,ol,dict(pen=round(float(pen*1000),1),alc=round(float(re.max()),3),munieca=round(float(bend.max())),giro=round(float(tw[np.abs(tw).argmax()])),codo=round(float(pol)),atras=yb,hombro=xs))
        co,xs,pole_l,Rl,ol,info=best;c=dict(k=k,x0=x0,bw=bw,xs=xs,pole=pole_l,Rl=Rl,ol=ol,sgn=sgn,sling=sp.get('sling',0),sp=sp,info=info);c['fin']={};
        for f in FN: c['fin'].update(s.flexloc(k,f,0))
        # lay it down for real: distance of the palm and of each finger to the cloth, on the standing pose
        for rnd in range(3):
            g1,h1=s.apply(G[:1],H[:1],c,np.ones(1),cal=1);sdp=s.sd(tr_,s.skin(g1[0],h1[0],s.pv[k]));mv=np.percentile(sdp,4)-(.006 if c['sling'] else -.001);c['ol']=c['ol']+Q[0].T@(-nv*np.clip(mv,-.05,.05))
            # the thumb: the opening that leaves it lying on the cloth, neither under it nor in the air
            bt=None
            for tz in(-36,-24,-12,0,12,24,36):
                for a_ in(-24,-10,4,18,32):
                    c['fin'].update(s.flexloc(k,'Thumb',a_,tz));g1,h1=s.apply(G[:1],H[:1],c,np.ones(1),cal=1);q=np.percentile(s.sd(tr_,s.skin(g1[0],h1[0],s.finv[k]['Thumb'])),[4,50])*1000;co=max(-q[0]-2,0)*2+max(q[0]-3,0)+max(q[1]-14,0)*.5+abs(tz)*.06+abs(a_)*.05
                    if bt is None or co<bt[0]: bt=(co,a_,tz)
            c['fin'].update(s.flexloc(k,'Thumb',bt[1],bt[2]));c.setdefault('flex',{})['Thumb']=(bt[1],bt[2])
            for f in FN[1:]:
                vs=s.tipv[k][f];bk=0
                rng=np.arange(-6,79,7) if f!='Thumb' else np.arange(-12,40,8)
                for a_ in rng:
                    c['fin'].update(s.flexloc(k,f,a_));g1,h1=s.apply(G[:1],H[:1],c,np.ones(1),cal=1);q=np.percentile(s.sd(tr_,s.skin(g1[0],h1[0],vs)),6);bk=a_
                    if q<(.0025 if not c['sling'] else .004): break
                    if c['sling'] and a_>25: break
                c.setdefault('flex',{})[f]=int(bk)
        # no finger sticks out from the row
        fl=c['flex'];L4=[fl[f] for f in FN[1:]];md=np.median(L4)
        for _ in range(3): L4=[float(np.clip(v,max(4,np.mean([L4[j] for j in(i-1,i+1) if 0<=j<4])-9),np.mean([L4[j] for j in(i-1,i+1) if 0<=j<4])+11)) for i,v in enumerate(L4)]
        for f,v in zip(FN[1:],L4): c['fin'].update(s.flexloc(k,f,v));fl[f]=round(v)
        c['fin']={i:np.asarray(m).reshape(-1,3,3)[0] for i,m in c['fin'].items()};g1,h1=s.apply(G[:1],H[:1],c,np.ones(1));X=s.sd(tr_,s.skin(g1[0],h1[0],s.handv[k]));c['info'].update(palma_mm=(np.percentile(s.sd(tr_,s.skin(g1[0],h1[0],s.pv[k])),[2,25,50])*1000).round(1).tolist(),dentro_mm=round(float(-np.percentile(X,1)*1000),1),dedos=c['flex']);return c
    def sgn(s,G,H,k):
        I=s.T.I;F=FULL[k];a,e,w=(H[:,I[F+x]] for x in('UpperArm','LowerArm','Hand'));p=np.cross(e-a,w-e);d=(p*G[:,I[F+'UpperArm'],:,0]).sum(1);q=np.linalg.norm(p,axis=1)>.01;return float(np.sign(np.median(d[q]))) if q.any() else 1.
    def apply(s,G,H,c,w,cal=0,bump=.07):
        """w: how much it presses in each frame"""
        T=s.T;I=T.I;k=c['k'];F=FULL[k];sg=SG[k];n=len(G);G=G.copy();H=H.copy();w=np.asarray(w,float);C=G[:,I['UpperChest']]@T.RR[I['UpperChest']].T;iu,il,ih=(I[F+x] for x in('UpperArm','LowerArm','Hand'))
        S0,E0,W0=H[:,iu].copy(),H[:,il].copy(),H[:,ih].copy();Gu0,Gl0,Gh0=G[:,iu].copy(),G[:,il].copy(),G[:,ih].copy();fin0={i:tr(G[:,T.par[i]])@G[:,i] for i in c['fin']}
        G[:,I[F+'Shoulder']]=C@rv(np.outer(w,[0,0,-sg*c['xs']]))@tr(C)@G[:,I[F+'Shoulder']];H=T.fk(G,H[:,0],H[:,1]);S_=H[:,iu];Q,p=s.attach(G,H,c['x0'],c['bw']);Wt=p+mc(Q,c['ol']);Rt=Q@c['Rl'];e0=unit(W0-S0);p0=(E0-S0)-((E0-S0)*e0).sum(1,keepdims=True)*e0;p0=p0/np.maximum(np.linalg.norm(p0,axis=1,keepdims=True),.01);p1=mc(C,c['pole'])
        if cal or (w>.9999).all(): W_,R_,pl=Wt,Rt,p1;fin={i:np.broadcast_to(m,(n,3,3)) for i,m in c['fin'].items()}
        else:
            a,b=mv(tr(C),W0-S0),mv(tr(C),Wt-S_);ww=w[:,None];r=np.linalg.norm(a,axis=1,keepdims=True)*(1-ww)+np.linalg.norm(b,axis=1,keepdims=True)*ww;ua,ub=unit(a),unit(b);an=np.arccos(np.clip((ua*ub).sum(1,keepdims=True),-1,1));sn=np.maximum(np.sin(an),1e-4);u=np.where(an>1e-3,(np.sin((1-ww)*an)*ua+np.sin(ww*an)*ub)/sn,ua*(1-ww)+ub*ww)
            q=unit(u*r+np.array([sg*.35,-1.,0])*(bump*4*w*(1-w))[:,None])*(r-.10*(T.UA[k]+T.FA[k])*(4*w*(1-w))[:,None]*ss((r/(T.UA[k]+T.FA[k])-.6)/.3));W_=S_+mv(C,q);R_=slerp(Gh0,Rt,w);pl=p0*(1-ww)+p1*ww+mc(C,np.array([sg*.9,-.25,-.35]))*(3*ww*(1-ww));fin={i:slerp(fin0[i],np.broadcast_to(m,(n,3,3)),w) for i,m in c['fin'].items()}
        E,We,re=s.ik(k,S_,W_,pl,w if not cal else 1.);Gu,Gl=s.frames(k,S_,E,We,c['sgn'])
        if not cal and not (w>.9999).all():   # what the hinge of a nearly straight arm had of its own fades away, so that w=0 is exactly the pose it had
            a0,b0=s.frames(k,S0,E0,W0,c['sgn']);i3=np.tile(np.eye(3),(n,1,1));Gu=Gu@slerp(i3,tr(a0)@Gu0,1-w);Gl=Gl@slerp(i3,tr(b0)@Gl0,1-w)
        H=s.setarm(G,H,k,Gu,Gl,R_,fin);return G,H
