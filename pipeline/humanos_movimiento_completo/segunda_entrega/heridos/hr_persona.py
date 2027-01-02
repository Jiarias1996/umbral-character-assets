"""one person: clips on the skeleton of 01 (b/NN) -> his body (h_rt, with his manners) -> hands that press on his own clothes.   hr_persona.py NN [regex]  -> V2/heridos/H/NN/cmp"""
import sys,os,glob,re,json;sys.path.insert(0,'/home/claude/scripts')
import bpy
from hr_press import *;import h_estilos,hr_people as PP
n=sys.argv[1];rx=sys.argv[2] if len(sys.argv)>2 else '.';B='/home/claude/work/V2/heridos/';O=f'{B}H/{n}/cmp/';os.makedirs(O,exist_ok=True)
T=target(n);T.path=f'{HW}{n}/rig.npz' if n!='01' else '/home/claude/work/FC/rig.npz';S=base();st=h_estilos.E.get(n,{});Pr=Press(T);q_=PP.P[n]
def body(c):
    d=dict(np.load(f'{B}b/{n}/{c}.npz'));G,H=d['G'].astype(float),d['H'].astype(float)
    if n!='01': d['G']=G;G,H,_=retarget(d,T,st)
    return d,G,H
def fist(G,H,k,w):   # a clenched hand
    F=FULL[k];I=T.I
    for f in FN:
        for i,m in Pr.flexloc(k,f,62 if f!='Thumb' else 22).items(): l=tr(G[:,T.par[i]])@G[:,i];G[:,i]=G[:,T.par[i]]@slerp(l,np.tile(m,(len(G),1,1)),w*.9)
    return T.fk(G,H[:,0],H[:,1])
XS=np.array([0,3,6,9,12,16,20,25,30,36,42.])
def libre(G,H,k,i0=False,i1=False,want=.006):
    """an arm that hangs free comes out of the hips and thighs of this body: the least opening from the shoulder that leaves elbow, forearm and hand outside. i0/i1: that end is Idle and is not touched"""
    F=FULL[k];I=T.I;sg=SG[k];m=len(G);C=G[:,I['UpperChest']]@T.RR[I['UpperChest']].T;AX=unit(C@np.array([0,1.,0]));A0,E0,W0=(H[:,I[F+b]] for b in('UpperArm','LowerArm','Hand'));Hd=G[:,I[F+'Hand']];M=[]
    for x in XS:
        Q=rv(AX*(-sg*x));p,rr=T.armpts(k,A0,A0+mv(Q,E0-A0),A0+mv(Q,W0-A0),Q@Hd);M.append(softmin((np.minimum(T.gaptrunk(T.totrunk(G,H,p))[0],T.gapthigh(G,H,p))-rr)[:,1:],.004))
    M=np.maximum.accumulate(np.stack(M,1)+np.linspace(0,1e-5,len(XS)),axis=1);x=np.where(M[:,0]<want,cross(M,XS,np.full(m,want)),0.);t=np.arange(m)
    if i0: x=x*ss(t/24.)
    if i1: x=x*ss((m-1-t)/24.)
    sm=Smooth(G);y=maximum_filter1d(x,13,mode='wrap' if sm.loop else 'nearest');x=np.maximum(sm.v(y,x),0);x[[0,-1]]=(y*0+x)[[0,-1]];Q=rv(AX*(-sg*x)[:,None])
    for i,b in enumerate(T.N):
        if (b.startswith(F) and b[len(F):].startswith(('UpperArm','LowerArm','Hand','Elbow')+FN)) or b=='WeaponSocket_'+k: G[:,i]=Q@G[:,i]
    tot=x.copy()
    # second look on the mesh itself, where the measured radii of trunk and thigh do not meet (the crease of the hip)
    fr=np.unique(np.r_[np.arange(0,m-1,8),m-1]);vs=np.r_[Pr.handv[k][::4],Pr.forev[k][::3]]
    for ps in range(3):
        H=T.fk(G,H[:,0],H[:,1]);dd=np.zeros(len(fr))
        for j,f in enumerate(fr):
            pp=Pr.skin(G[f],H[f]);tt,_=Pr.tree(pp,{'L','R'});q=sorted((tt.find_nearest(Vector(pp[i]))[3] for i in vs if dentro(tt,pp[i])),reverse=True);dd[j]=q[1] if len(q)>1 else 0
        if dd.max()<.007: break
        L=np.linalg.norm(H[fr][:,I[F+'Hand']]-H[fr][:,I[F+'UpperArm']],axis=1);a_=np.degrees(np.where(dd>.004,dd+.003,0)/np.maximum(L,.25))*1.15;x=np.interp(t,fr,a_)
        if i0: x=x*ss(t/24.)
        if i1: x=x*ss((m-1-t)/24.)
        x=np.maximum(sm.v(maximum_filter1d(x,9,mode='wrap' if sm.loop else 'nearest'),x),0);tot+=x;C=G[:,I['UpperChest']]@T.RR[I['UpperChest']].T;AX=unit(C@np.array([0,1.,0]));Q=rv(AX*(-sg*x)[:,None])
        for i,b in enumerate(T.N):
            if (b.startswith(F) and b[len(F):].startswith(('UpperArm','LowerArm','Hand','Elbow')+FN)) or b=='WeaponSocket_'+k: G[:,i]=Q@G[:,i]
    return G,T.fk(G,H[:,0],H[:,1]),float(tot.max())
DIR=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))]
def dentro(t,p):
    v=0
    for d in DIR:
        o=Vector(p);c=0
        for _ in range(24):
            h=t.ray_cast(o,d,3.)
            if h[0] is None: break
            c+=1;o=h[0]+d*1e-4
        v+=c%2
    return v>=4
def cal(clips,press):
    """frames where the placing is decided: the first one is the standing (or walking) pose"""
    g,h=[],[]
    for c,fr in clips: d,G,H=body(c);f=[int(x*(len(G)-1)) for x in fr];g.append(G[f]);h.append(H[f]-H[f][:,:1]*[1,1,0])
    G,H=np.concatenate(g),np.concatenate(h);o=[]
    for j,(k,sp) in enumerate(press.items()):
        ex={k}|(set(press) if sp['on']=='trunk' and j==0 else {x for x in press if x!=k and list(press).index(x)>j})|({x for x in 'LR' if x!=k and x not in press} if sp['on']!='arm' else set())
        c=Pr.calibrate(k,sp,G,H,ex,None);G,H=Pr.apply(G,H,c,np.ones(len(G)));o.append(c);print(n,k,sp,c['info'],flush=True)
    return o
if __name__=='__main__':
    R={};inj=cal([('Injured_Idle',(0,q_['wince'][0]%1)),('Injured_Walk',(0,.2,.4,.6,.8))],q_['press']);lp=cal([('Limp_Walk',(0,.2,.4,.6,.8)),('Limp_Run',(.1,.5,.8))],PP.LIMP_PRESS[n]) if n in PP.LIMP_PRESS else []
    for f in sorted(glob.glob(f'{B}b/{n}/[A-Z]*.npz')):
        c=os.path.basename(f)[:-4]
        if not re.match(rx,c): continue
        d,G,H=body(c);m=len(G);cs=inj if c.startswith('Injured') else lp;G0,H0=G,H
        for j,x in enumerate(cs):
            if c.startswith('Injured'): w=d['pw_'+x['k']] if 'pw_'+x['k'] in d else np.ones(m)
            else: w=np.ones(m) if c in('Limp_Walk','Limp_Run') else d['wu']
            if len(cs)>1 and (w<1).any(): w=ss((w*1.25-(.0 if j==0 else .25)))   # one hand first, the other after
            G,H=Pr.apply(G,H,x,np.clip(w,0,1))
        pr=q_['press'] if c.startswith('Injured') else PP.LIMP_PRESS.get(n,{})
        for k in 'LR':
            if k not in pr: G,H,xm=libre(G.copy(),H,k,c in('Injured_Enter','Limp_Walk_Start','Limp_Run_Start'),c in('Injured_Exit','Limp_Walk_Stop','Limp_Run_Stop'));print(n,c,'brazo libre',k,'se abre',round(xm,1))
        if q_.get('fist') and c.startswith('Injured'): H=fist(G,H,q_['fist'],d['pw_R'] if 'pw_R' in d else np.ones(m))
        k_=st.get('stride',1.)*T.leg/S.leg if n!='01' else 1.;np.savez(O+c+'.npz',names=T.N,G=G.astype(np.float32),H=H,TV=np.array(d['TV'],float)*k_,travel=float(d['travel'])*k_,fps=120.,**{k:d[k] for k in('aliento','puntada') if k in d})
