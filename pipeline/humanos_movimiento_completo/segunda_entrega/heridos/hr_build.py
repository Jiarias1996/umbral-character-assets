"""all the wounded clips of one person on the skeleton of humano 01.   hr_build.py NN -> V2/heridos/b/NN/*.npz  (pw_L, pw_R: how much each hand presses, per frame)"""
import sys,os,json;n_=sys.argv[1];sys.path.insert(0,'/home/claude/scripts');os.environ['W_']='/home/claude/work/'
import numpy as np
from hr_bridge import *;import hr_bridge as BR
from hr_gait import Src,path
import hr_people as PP,hr_cfg as CF
from scipy.ndimage import gaussian_filter1d as gf
B='/home/claude/work/V2/heridos/';O=f'{B}b/{n_}/';os.makedirs(O,exist_ok=True);p_=PP.P[n_]
rv=lambda v:Ro.from_rotvec(np.radians(v)).as_matrix();tr=lambda A:np.swapaxes(A,-1,-2);lg=lambda M:np.degrees(Ro.from_matrix(M).as_rotvec())
st=lambda t,a,b:(lambda x:x*x*(3-2*x))(np.clip((np.asarray(t,float)-a)/(b-a),0,1))
TRK=['Hips','Spine','Chest','UpperChest'];ARM=lambda F:[i for i,x in enumerate(N) if x.startswith(F) and not any(k in x for k in('Leg','Foot','Toes','Knee'))]+[I['WeaponSocket_'+F[0]]]
D=lambda G,b:G[...,I[b],:,:]@RR[I[b]].T
IDL=dict(np.load('/home/claude/work/N/cmp/Idle.npz'));IG,IH=IDL['G'].astype(float),IDL['H'].astype(float);LI=len(IG)-1
def hipc(G,H): DR=D(G,'Hips');return H[:,1]-np.einsum('nij,j->ni',DR,RH[1]-hc)
IP=hipc(IG,IH);FA={s:IH[0,FT[s]] for s in full}
def save(nm,G,H,root,**k):
    G=G.copy();H=H.copy();G[:,0]=RR[0];H[:,0]=root;np.savez(O+nm+'.npz',names=N,G=G,H=H,fps=120.,TV=np.array(root[-1]-root[0]),travel=abs(float(root[-1][1]-root[0][1])),ev=json.dumps({'L':[],'R':[]}),**k)
# axes of the body: forward lean = turn about +x (head goes to -y); side lean + = to her left (+x) = turn about -... about y
def lean(fwd,side,yaw=0): return Ro.from_euler('zyx',[yaw,side,fwd],degrees=True).as_matrix()   # x: + brings the head to -y ; y: + brings the head to +x
def posture(G,P,q,w=1.):
    """adds a lean, more the higher the bone; the arms follow a little; the head drops"""
    G=G.copy();n=len(G);w=np.broadcast_to(w,(n,)).astype(float);f,s,h,hy=(q.get(k,0) for k in('fwd','side','head','turn'))
    def R(k,extra=0,ey=0): return Ro.from_euler('zyx',np.stack([ey*w,s*k*w,(f*k+extra)*w],1),degrees=True).as_matrix()
    old=G.copy()
    for b,k in(('Spine',.35),('Chest',.7),('UpperChest',1.)): G[:,I[b]]=R(k)@G[:,I[b]]
    for F in full.values():
        for i in ARM(F): G[:,i]=R(1. if 'Shoulder' in N[i] else .45)@G[:,i]
        op=q.get('abre'+F[0],0)   # an arm that hung across the legs is opened a little, by hand
        if op:
            for i in ARM(F):
                if 'Shoulder' not in N[i]: G[:,i]=Ro.from_euler('y',(-op if F=='Left' else op)*w[:,None],degrees=True).as_matrix()@G[:,i]
    G[:,I['Neck']]=R(1.,h*.5,hy*.4)@G[:,I['Neck']];G[:,I['Head']]=R(.85,h,hy)@G[:,I['Head']];return G
def refk(G,P,A): G,H,ov=solve(G,P,A);return G,H,ov
def loop_of(t,m,post,nm):
    """the captured loop with the posture of the person, starting just before the bad foot leaves the floor"""
    d=dict(np.load(f'{B}w/{CF.key(t,m)}.npz'));G,H=d['G'].astype(float),d['H'].astype(float);r_=p_.get('ritmo',{}).get(nm,1.)
    if r_!=1: from tr_run import resamp;G,H=resamp(G,H,int(round((len(G)-1)/r_/2))*2)   # the same steps, a little quicker
    P=hipc(G,H);A={s:H[:,FT[s]].copy() for s in full};G=posture(G,P,post);TV=np.array(d['TV'],float)
    if post.get('fwd',0)>0: P=P+[0,.0022*post['fwd'],0]
    G,H,ov=solve(G,P,A);L=len(G)-1;H[:,0]=np.outer(np.arange(L+1)/L,TV);tmp=O+'_'+nm+'.npz';np.savez(tmp,names=N,G=G,H=H,fps=120.,TV=TV,travel=abs(TV[1]),ev=json.dumps({'L':[],'R':[]}))
    bad=CF.BADLEG(t,m);sw=swings(clip(tmp))[bad];x=min(q[0] for q in sw if q[0]>=5);k=int(x-5)%L;i=np.arange(L+1)+k;q=i//L;j=i%L;root=TV*k/L;H2=H[j]+q[:,None,None]*TV-root;G2=G[j];rt=np.outer(np.arange(L+1)/L,TV);os.remove(tmp);save(nm,G2,H2,rt,rodado=k);print(nm,t,m,'mala',bad,'largo',L,'avance',TV.round(2)[1],'m/s',round(-TV[1]/L*120,2),'rueda',k,'alcance',round(ov,3),flush=True);return bad
# ------------------------------------------------ standing, hurt
SEG=[('Hips',.11,.5),('Spine',.10,.5),('Chest',.10,.5),('UpperChest',.15,.5),('Head',.08,.4)]
def com(H):
    g=lambda b:H[:,I[b]];o=.14*(g('Hips')*.6+g('Spine')*.4)+.18*(g('Spine')+g('Chest'))/2+.18*(g('UpperChest')*.5+g('Neck')*.5)+.08*(g('Head')+[0,0,.1])
    for F in full.values(): o=o+.03*(g(F+'UpperArm')+g(F+'LowerArm'))/2+.022*(g(F+'LowerArm')*.4+g(F+'Hand')*.6)+.10*(g(F+'UpperLeg')*.57+g(F+'LowerLeg')*.43)+.045*(g(F+'LowerLeg')*.57+g(F+'Foot')*.43)+.013*(g(F+'Foot')+g(F+'Toes'))/2
    return o/(.58+2*(.03+.022+.10+.045+.013))
def heelup(a,s):   # foot turned on the ball by a degrees, the ball stays on its mark
    f,t=FT[s],TO[s];Gf,Gt=IG[0,f],IG[0,t];ax=np.cross([0,0,1.],(IH[0,t]-IH[0,f])*[1,1,0]);ax/=np.linalg.norm(ax);R=rv(ax*a);b=IH[0,t];return R@Gf,Gt,b+R@(IH[0,f]-b)
def standing(src):
    """the standing posture out of the way this person walks hurt, and the small movements of a captured person standing"""
    W=dict(np.load(O+'Injured_Walk.npz'));WG=W['G'].astype(float);bad=src;good={'L':'R','R':'L'}[bad];tk,f0,sec,mir,g=p_['idle'];post=p_['post']
    m=lambda M:Ro.from_matrix(M).mean().as_matrix();base={}
    yh,rh,ph=Ro.from_matrix(m(D(WG,'Hips'))).as_euler('ZYX',degrees=True);H0=Ro.from_euler('ZYX',[yh*.3,0,min(ph,24)*.8],degrees=True).as_matrix()   # on both feet the pelvis squares up
    hd=Ro.from_euler('ZYX',[(4 if good=='L' else -4),(-3.5 if good=='L' else 3.5),0],degrees=True).as_matrix();H0=hd@H0   # the side without weight drops
    yc,rc,pc=Ro.from_matrix(m(D(WG,'UpperChest'))).as_euler('ZYX',degrees=True);C0=Ro.from_euler('ZYX',[yc*.35,rc*.9,pc*.92],degrees=True).as_matrix();ye,re,pe=Ro.from_matrix(m(D(WG,'Head'))).as_euler('ZYX',degrees=True);E0=Ro.from_euler('ZYX',[ye*.3,re*.8,pe+5],degrees=True).as_matrix()
    S=Src(path(tk),heading=np.array([0,-1,0.]));fp=S.fps;n=int(round(sec*120/2)*2);x=.55;a,b=f0,f0+sec*fp;lt=(S.J['Lth']-S.J['Rth'])[int(a):int(b)].mean(0);yw=np.arctan2(lt[1],lt[0]);Z=Ro.from_euler('z',-yw).as_matrix()
    M=np.diag([-1.,1,1])
    def take(k):
        R=Z@S.R[k]
        if mir: k2=k if k[0] not in'LR' or k=='Lfoo' else k;R=M@R@M
        q=Ro.from_matrix(R).as_quat();q*=np.cumprod(np.r_[1,np.where((q[1:]*q[:-1]).sum(1)<0,-1,1)])[:,None];return q
    def samp(q,t): i=np.clip(t.astype(int),0,len(q)-2);w=(t-i)[:,None];return q[i]*(1-w)+q[i+1]*w
    t=a+np.arange(n+1)/120*fp;xf=x*fp;u=t-(b-a);w=st(t,b-xf,b)[:,None]   # the end dissolves into what came before the beginning
    def dev(k):
        q=gf(take(k),fp/120*4,axis=0);v=samp(q,t)*(1-w)+samp(q,np.maximum(u,0))*w;R=Ro.from_quat(v/np.linalg.norm(v,axis=1,keepdims=True));m_=R.mean();r=(R*m_.inv()).as_rotvec();r=np.tanh(r*g/np.radians(11))*np.radians(11);return Ro.from_rotvec(r).as_matrix()
    dh,dt_,de=dev('hips'),dev('sp3'),dev('head');hp=gf(np.einsum('ij,nj->ni',Z,S.J['hips'])*([-1,1,1] if mir else [1,1,1]),fp/120*5,axis=0);pd=samp(hp,t)*(1-w)+samp(hp,np.maximum(u,0))*w;pd=(pd-pd.mean(0))*min(g,1.6);pd=np.tanh(pd/.03)*.03
    # breathing, by hand: fast, shallow, uneven; in shorter than out
    nb,amp=p_['br'];tt=np.arange(n+1)/n;rg=np.random.default_rng(int(n_)*7);du=1+.28*(rg.random(nb)-.5);du=np.r_[0,np.cumsum(du/du.sum())];br=np.zeros(n+1);ph0=.06
    for i in range(nb):
        h=.75+.5*rg.random()
        for sh in(-1,0,1): z=(tt-ph0-sh-du[i])/(du[i+1]-du[i]);br+=h*np.where((z>0)&(z<1),st(z,0,.36)-st(z,.40,.93),0)
    br=gf(np.r_[br[:-1]]*1.,5,mode='wrap');br=np.r_[br,br[0]]
    # the stab of pain, by hand: fast in, slow out, later in the head
    tw,cu,si,hdn,ht=p_['wince'];T=n/120;e=lambda d,r0,r1:(lambda z:np.where(z<0,st(z,-r0,0),1-st(z,.12,r1)))(((tt-tw+.5)%1-.5)*T-d);wi,wh=e(0,.24,1.35),e(.10,.30,1.7);tre=np.sin(2*np.pi*np.arange(n+1)/120*6.5)*wi*.25
    G=np.tile(IG[:1],(n+1,1,1,1))
    Rm=lambda y,r,p:Ro.from_euler('ZYX',np.stack([y+0*tt,r+0*tt,p+0*tt],1),degrees=True).as_matrix()
    Dh=Rm(0,0,wi*cu*.3)@dh@H0;Dc=Rm(wi*ht*.12,wi*si,wi*cu-br*amp+tre)@dt_@C0;Dl=Rm(wh*ht,wi*si*.6,wh*hdn-br*amp*.45)@de@E0
    rel=lambda A,B_,k:A@rv(lg(tr(A)@B_)*k);G[:,1]=Dh@RR[1]
    for b_,k in(('Spine',.33),('Chest',.68)): G[:,I[b_]]=rel(Dh,Dc,k)@RR[I[b_]]
    G[:,I['UpperChest']]=Dc@RR[I['UpperChest']];G[:,I['Neck']]=rel(Dc,Dl,.45)@RR[I['Neck']];G[:,I['Head']]=Dl@RR[I['Head']]
    for s,F in full.items():   # arms: how she carries them walking, with the small movements of the capture
        sg=1 if s=='L' else -1;Dcw=D(WG,'UpperChest')
        cl=m(tr(Dcw)@WG[:,I[F+'Shoulder']]);Ts=Dc@rv(np.stack([0*br,-sg*br*amp*.7-sg*wi*3.5,0*br],1))@cl;G[:,I[F+'Shoulder']]=Ts
        k_=(('L' if s=='R' else 'R') if mir else s);du_=dev(k_+'ua');U0=m(tr(Dcw)@WG[:,I[F+'UpperArm']]);U=rel(Dc,np.tile(m(Dc),(n+1,1,1)),.5)@U0;U=rv(lg(du_)*.6)@U;G[:,I[F+'UpperArm']]=U
        for i in ARM(F):
            if N[i] in(F+'Shoulder',F+'UpperArm'): continue
            p=par[i];G[:,i]=G[:,p]@m(tr(WG[:,p])@WG[:,i])
    # feet on the marks of Idle; the bad one only rests on its ball
    ho=p_['heel'];A={};hl=np.full(n+1,float(ho))+wi*ho*.5
    for s in full:
        if s==bad and ho>0:
            o=[heelup(h,s) for h in hl];G[:,FT[s]]=np.array([x_[0] for x_ in o]);G[:,TO[s]]=np.array([x_[1] for x_ in o]);A[s]=np.array([x_[2] for x_ in o])
        else: A[s]=np.tile(FA[s],(n+1,1))
    # the weight goes over the good foot
    P=np.zeros((n+1,3));ms=lambda s:IH[0,FT[s]]*.45+IH[0,TO[s]]*.55;share=.5 if ho==0 else .5+min(.28,.16+ho*.011);share=.58 if ho==0 else share;goal=ms(good)*share+ms(bad)*(1-share);kn=p_.get('knee',16 if pc<30 else 30);HpO=lambda s:np.einsum('nij,j->ni',Dh,RH[I[full[s]+'UpperLeg']]-hc)
    P[:,:2]=goal[:2];P[:,2]=.8;
    for it in range(8):
        a_,b_=LT[good],LS[good];r=np.sqrt(a_*a_+b_*b_+2*a_*b_*np.cos(np.radians(kn+wi*7)));d=A[good]-P-HpO(good);P[:,2]+=(A[good][:,2]+np.sqrt(np.maximum(r*r-(d[:,:2]**2).sum(1),.05))-(P+HpO(good))[:,2]);Gq,Hq,ov=solve(G,P,A);c_=com(Hq).mean(0);P[:,:2]+=goal[:2]-c_[:2]
        xg,xb=FA[good][0],FA[bad][0];xm=(xg+xb)/2;f_=(P[0,0]-xm)/(xg-xm);P[:,0]=xm+(xg-xm)*np.clip(f_,.12,.66)   # the pelvis never goes beyond the good foot
    P=P+pd*[1,1,.5]+np.c_[0*br,0*br,br*.0025];G,H,ov=solve(G,P,A);print('quieto',n,'cuadros, rodillas',{s:np.round([knee(H,s).min(),knee(H,s).max()]).tolist() for s in full},'pelvis corre',((P-IP[0]).mean(0)*1000).round(),'alcance',round(ov,3),'tronco adelante',round(float(pc)),flush=True)
    save('Injured_Idle',G,H,np.zeros((n+1,3)),aliento=br,puntada=wi);return G,P,A
def prog(spec):
    """how fast somebody really folds over (or straightens up): advance of trunk, hips height and head of the take, from 0 to 1"""
    tk,a,b,sec=spec;rev=a>b;a,b=min(a,b),max(a,b);S=Src(path(tk),heading=np.array([0,-1,0.]));J=S.J;fp=S.fps;n=int(round(sec*120))
    lt=gf(J['Lth']-J['Rth'],fp/4,axis=0);f=np.c_[lt[:,1],-lt[:,0]];f/=np.linalg.norm(f,axis=1,keepdims=True);an=lambda p,q:np.degrees(np.arctan2(((J[q]-J[p])[:,:2]*f).sum(1),(J[q]-J[p])[:,2]));o={}
    for k,v in(('tronco',an('hips','neck')),('cadera',J['hips'][:,2]),('cabeza',an('neck','headend'))):
        v=gf(v,fp/22)[a:b+1];v=v[::-1] if rev else v;v=(v-v[0])/(v[-1]-v[0]) if abs(v[-1]-v[0])>1e-6 else np.linspace(0,1,len(v));x=np.interp(np.linspace(0,len(v)-1,n+1),np.arange(len(v)),v);t=np.arange(n+1)/n
        x=np.clip(x,-.06,1.09);e=st(t,0,1);k_=np.minimum(st(t,0,.16),1-st(t,.80,1));x=x*k_+e*(1-k_) if 0 else x*k_+np.where(t<.5,0,1)*(1-k_);o[k]=gf(np.r_[np.zeros(30),x,np.ones(30)],5)[30:-30];o[k]=o[k]*st(t,0,.05)*(t<.5)+np.where(t>=.5,1-(1-o[k])*(1-st(t,.95,1)),0)
    return o
def change(nm,spec,g,Pj,Aj,into):
    o=prog(spec);n=len(o['tronco'])-1;t=np.arange(n+1);L=len(g)-1;a=(IG[t%LI],IP[t%LI]) if into else (IG[(t-n)%LI],IP[(t-n)%LI]);j=(t-n)%L if into else t%L;b=(g[j],Pj[j]);w={k:(v if into else 1-v) for k,v in o.items()};G=a[0].copy()
    u=t/n;hand=st(u,.06,.55) if into else 1-st(u,.34,.97);hand=np.where(t==0,0. if into else 1.,np.where(t==n,1. if into else 0.,hand))
    wt,wh=w['tronco'],w['cabeza'];wf=(st(u,.35,.85) if into else 1-st(u,.15,.65));wp=np.stack([(st(u,.10,.9) if into else 1-st(u,.10,.85)),wt,w['cadera']],1);wh=np.clip(.5*wh+.5*(st(u,0,.5) if into else 1-st(u,.3,1)),-.05,1.08);
    for i in range(1,len(N)):
        x=N[i];arm=any(x.startswith(F) for F in full.values()) and i in ARM('Left')+ARM('Right') or x.startswith('WeaponSocket')
        if x in TRK: G[:,i]=slerp(a[0][:,i],b[0][:,i],wt*(1. if x!='Hips' else .9)+(0 if x!='Hips' else .1*w['cadera']))
        elif x in('Neck','Head'): G[:,i]=slerp(a[0][:,i],b[0][:,i],wh)
    for F in full.values():
        for i in sorted(ARM(F)):
            p=par[i];l=slerp(tr(a[0][:,p])@a[0][:,i],tr(b[0][:,p])@b[0][:,i],wt if 'Shoulder' in N[i] else np.clip(.5*wt+.5*hand,0,1.05));G[:,i]=G[:,p]@l
    A={}
    for s in full:
        A[s]=FA[s]*(1-wf)[:,None]+Aj[s][j]*wf[:,None]
        for i in LEGS[s]+[I[full[s]+q] for q in('UpperLeg','LowerLeg')]: G[:,i]=slerp(a[0][:,i],b[0][:,i],wf)
        # the ball stays on its mark while the heel rises
        bl=A[s]+np.einsum('nij,j->ni',G[:,FT[s]],BO[s]);A[s]=A[s]+(IH[0,TO[s]]-bl)
    P=a[1]*(1-wp)+b[1]*wp;e0,e1=(0,n);G,H,ov=solve(G,P,A);save(nm,G,H,np.zeros((n+1,3)),pw_L=hand,pw_R=hand);print(nm,n,'cuadros alcance',round(ov,3),flush=True)
def stumble(bad):
    """the bad leg gives way while walking: drop of the hips, fold and sway of the trunk and loss of speed of a real one, over her own steps; the feet keep their marks"""
    tk,a,b,kz,kp=p_['falla'];S=Src(path(tk),heading=np.array([0,-1,0.]));J=S.J;fp=S.fps;lt=gf(J['Lth']-J['Rth'],fp/4,axis=0);lt=lt*[1,1,0]/np.linalg.norm(lt[:,:2],axis=1,keepdims=True);f=np.c_[lt[:,1],-lt[:,0],0*lt[:,0]];up=J['neck']-J['hips'];hu=J['headend']-J['neck']
    an=lambda u:np.degrees(np.arctan2((u*f).sum(1),u[:,2]));cu=[J['hips'][:,2],an(up),np.degrees(np.arctan2((up*lt).sum(1),up[:,2])),an(hu)];v=np.linalg.norm(np.gradient(gf(J['hips'],fp/12,axis=0),axis=0)[:,:2],axis=1)*fp
    n=b-a;t=np.arange(n+1)/n;e=st(t,0,.14)*(1-st(t,.84,1));o=[]
    for c in cu: c=gf(c,3)[a:b+1];c=c-(c[0]+(c[-1]-c[0])*t);o.append(c*e)
    dz,dp,dr,dh=o;dz=np.minimum(dz,.004);dr=dr-gf(dr,40)*0;k0=int(dz.argmin());sb=1 if bad=='L' else -1;dr=dr*(sb*np.sign(dr[k0]) if abs(dr[k0])>2 else 1);rv_=np.clip(v[a:b+1]/np.percentile(v[a:b+1],75),.3,1.12);rv_=1+(rv_-1)*e
    W=clip(O+'Injured_Walk.npz');L=W.L;cl=clearance(W.G,W.H)[bad][:L];vb=np.linalg.norm(np.diff(W.H[:,TO[bad],:2],axis=0),axis=1)[:L]*120;on=(cl<.006)&(vb<.15);K=max(1,int(np.ceil((n*.9+50)/L)));xs=[x for x in range(K*L) if on[x%L]]
    adv=np.r_[0,np.cumsum(rv_)];best=min(((abs((x0+adv[k0])-x1)*0+abs((x0+adv[k0])-K*L*.5),x0) for x1 in xs for x0 in[int(round(x1-adv[k0]))] if x0>=14 and x0+adv[n]<K*L-10 and on[int(min(x1+12,K*L-1))%L] and on[(x1-10)%L]),default=None)
    if best is None: K+=1;xs=[x for x in range(K*L) if on[x%L]];best=min((abs(x1-K*L*.5),int(round(x1-adv[k0]))) for x1 in xs if on[(x1+12)%L] and on[(x1-10)%L] and x1-adv[k0]>=14)
    x0=best[1];x=np.r_[np.arange(x0),x0+adv[:n+1]];r=K*L-x[-1];m=int(np.ceil(r));x=np.r_[x,x[-1]+np.arange(1,m+1)*r/m];N_=len(x);pad=lambda c:np.r_[np.zeros(x0),c,np.zeros(N_-x0-n-1)];dz,dp,dr,dh=(gf(pad(c),4) for c in(dz*kz,dp*kp,dr*.45,dh*.5));x=np.r_[x[:1],gf(x,4)[1:-1],x[-1:]] if 0 else x
    q=W.at(x);G,P,A=q['G'],q['P'].copy(),{s:q[s] for s in full};dp=np.clip(dp,-6,22);Ro_=lambda p,r_,y=0:Ro.from_euler('zyx',np.stack([y+0*p,r_,p],1),degrees=True).as_matrix();env=np.clip(-dz/max(-dz.min(),1e-6),0,1);env=gf(env,6)
    for b_,k in(('Hips',.3),('Spine',.55),('Chest',.8),('UpperChest',1.),('Neck',1.)): G[:,I[b_]]=Ro_(dp*k,dr*k)@G[:,I[b_]]
    G[:,I['Head']]=Ro_(dp*.7+np.clip(dh,-4,10),dr*.7)@G[:,I['Head']]
    for s,F in full.items():
        sg=1 if s=='L' else -1;fl=np.r_[np.zeros(7),env[:-7]]
        for i in ARM(F): G[:,i]=Ro_(dp*(1. if 'Shoulder' in N[i] else .2)-(0 if 'Shoulder' in N[i] else 14)*fl,dr*.5-(0 if 'Shoulder' in N[i] else sg*-16)*fl)@G[:,i]   # the arms open to keep the balance (by hand)
    P[:,2]+=dz;P[:,1]-=env*.03;G,H,ov=solve(G,P,A);root=np.outer(x/L,W.TV);print('Injured_Stumble',tk,a,b,N_-1,'cuadros, vueltas',K,'baja mm',round(dz.min()*1000),'dobla',round(dp.max()),'lado',round(float(dr[np.abs(dr).argmax()])),'peor momento',x0+k0,'alcance',round(ov,3),flush=True);save('Injured_Stumble',G,H,root,peor=x0+k0)
if __name__=='__main__':
    only=sys.argv[2] if len(sys.argv)>2 else 'aib'
    if 'a' in only or 'i' in only:
        bad=loop_of(*CF.INJ[n_],p_['post'],'Injured_Walk');G,P,A=standing(bad);change('Injured_Enter',p_['enter'],G,P,A,1);change('Injured_Exit',p_['exit'],G,P,A,0)
        stumble(bad)
        run(O+'Injured_Walk_Start.npz','start',O+'Injured_Walk.npz',O+'Injured_Idle.npz',0,{'last':0,**p_.get('br_a',{})});run(O+'Injured_Walk_Stop.npz','stop',O+'Injured_Walk.npz',O+'Injured_Idle.npz',0,{'last':0,**p_.get('br_a',{})})
    if 'b' in only:
        IDF='/home/claude/work/N/cmp/Idle.npz'
        for nm,tb,po in(('Limp_Walk',CF.LIMP,PP.LIMP_POST),('Limp_Run',CF.RUN,PP.RUN_POST)):
            loop_of(*tb[n_],po[n_],nm);run(O+nm+'_Start.npz','start',O+nm+'.npz',IDF,0,{'last':0,**p_.get('br_'+nm,{})});run(O+nm+'_Stop.npz','stop',O+nm+'.npz',IDF,0,{'last':0,**p_.get('br_'+nm,{})})
