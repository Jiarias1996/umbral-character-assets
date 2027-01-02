"""Anatomical, contact-preserving retarget of a captured walk onto the UMBRAL human skeleton.
No motion is synthesised here: every angle curve comes from the capture; the settings below are static offsets
(rest-pose compensation, posture) or hand-keyed corrections listed in POLISH.
  python retarget.py cfg.json out.npz"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import level,smooth
from scipy.signal import butter,filtfilt
from scipy.spatial.transform import Rotation as Ro,Slerp
from scipy.interpolate import PchipInterpolator,CubicSpline
cfg=json.load(open(sys.argv[1]));rig=np.load('/home/claude/work/rig.npz') if 'rig' not in cfg else np.load(cfg['rig'])
N=[str(x) for x in rig['names']];I={n:i for i,n in enumerate(N)};par=rig['par'];RH=rig['head'];RT=rig['tail'];RR=rig['R'];V=rig['v'];W=rig['W']
X_,Y_,Z_=np.eye(3)
def rx(a): return Ro.from_euler('x',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def ry(a): return Ro.from_euler('y',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def rz(a): return Ro.from_euler('z',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def axr(ax,a): return Ro.from_rotvec(np.radians(np.asarray(a))[...,None]*ax).as_matrix()
def sl(A,B,w):   # A->B fraction w, per frame
    d=Ro.from_matrix(np.einsum('nji,njk->nik',A,B)).as_rotvec();return A@Ro.from_rotvec(d*np.reshape(w,(-1,1))).as_matrix()
def frame(y,x):  # columns x,y,z orthonormal, y exact
    y=unit(y);x=unit(x-(x*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
# ---------------- source ----------------
SIDE=cfg.get('dir')=='side';AX=0 if SIDE else 1;f0,L=cfg['f0'],cfg['L'];n=L+1
def side_heading(path,a,b,f,l):   # facing direction = perpendicular to the travel of the chosen cycle
    q=Src(path,a,b,heading=np.array([0,-1,0.]));d_=q.J['hips'][f+l]-q.J['hips'][f];lt=(q.J['Lth']-q.J['Rth'])[f:f+l].mean(0);return np.array([d_[1],-d_[0],0])*(1 if d_@lt>0 else -1)
def cyc_heading(path,a,b,f,l): q=Src(path,a,b,heading=np.array([0,-1,0.]));return q.J['hips'][f+l]-q.J['hips'][f]
def face_heading(path,a,b,f,l): q=Src(path,a,b,heading=np.array([0,-1,0.]));lt=(q.J['Lth']-q.J['Rth'])[f:f+l].mean(0);return np.array([lt[1],-lt[0],0])
def ground0(S):   # standing still: only the floor height can be measured
    z=np.median(np.r_[S.J['Ltoe'][:,2],S.J['Rtoe'][:,2]])
    for d in S.J: S.J[d]=S.J[d]-[0,0,z]
    return 0.0
hdg=side_heading(cfg['src'],cfg.get('a'),cfg.get('b'),f0,L) if SIDE else cyc_heading(cfg['src'],cfg.get('a'),cfg.get('b'),f0,L) if cfg.get('cyc_heading') else face_heading(cfg['src'],cfg.get('a'),cfg.get('b'),f0,L) if cfg.get('facing') else None
BACK=bool(cfg.get('back'));TURN=bool(cfg.get('turn'))   # the heading changes during the take
if cfg.get('open_face'): hdg=face_heading(cfg['src'],cfg.get('a'),cfg.get('b'),cfg['open_face'][0],cfg['open_face'][1]-cfg['open_face'][0])
elif cfg.get('open'): hdg=cyc_heading(cfg['src'],cfg.get('a'),cfg.get('b'),cfg['open_heading'][0],cfg['open_heading'][1]-cfg['open_heading'][0])
S=Src(cfg['src'],cfg.get('a'),cfg.get('b'),heading=hdg);tilt=level(S,AX) if not cfg.get('still') else ground0(S);smooth(S,cfg.get('hz',9));fps=S.fps
if cfg.get('floor_fix'):
    # the captured skeleton floats a few cm over/under the floor while a foot is planted (rigid bones fitted to markers):
    # measure it on the planted foot and move the whole body vertically by that amount
    from scipy.ndimage import gaussian_filter1d as _g1
    _num=np.zeros(S.n);_den=np.full(S.n,1e-3)
    for _s in'LR':
        _t=S.J[_s+'toe'];_a=S.J[_s+'ft'];_v=np.linalg.norm(np.gradient(_t,axis=0),axis=1)*fps;_va=np.linalg.norm(np.gradient(_a,axis=0),axis=1)*fps
        _q=(_v<.04)&(_va<.04);_q=_q if _q.sum()>4 else (_v+_va)<=np.sort(_v+_va)[14];_z0=np.median(_t[_q,2]);_w=np.clip(1-_v/cfg.get('floor_v',.35),0,1)**2*np.clip((.07-(_t[:,2]-_z0))/.03,0,1);_num+=_w*(_t[:,2]-_z0);_den+=_w
    _c=_g1(_num,cfg['floor_fix'])/_g1(_den,cfg['floor_fix']);print('floor error cm',round(float(_c.min()*100),1),round(float(_c.max()*100),1))
    for _d in S.J: S.J[_d]=S.J[_d]-np.c_[np.zeros(S.n),np.zeros(S.n),_c]
if cfg.get('mirror'):   # the same take seen in a mirror: left and right limbs trade places
    _M=np.array([-1,1,1.]);_sw=lambda k:{'L':'R','R':'L'}.get(k[0],k[0])+k[1:]
    S.J={_sw(k):v*_M for k,v in S.J.items()};S.R={_sw(k):v*_M[None,:,None]*_M[None,None,:] for k,v in S.R.items()}
if cfg.get('open'):
    # a change of gait does not repeat: play the take forwards and backwards, so that the loop steps below leave it untouched
    # (only the first half is used)
    for _D in(S.J,S.R):
        for _d in _D: _x=_D[_d][f0:f0+n];_D[_d]=np.concatenate([_x,_x[::-1][1:]])
    f0,L=0,2*L;n=L+1;S.n=n
E=int(.35*fps)
if 'toes' not in cfg: pass
J,R=S.J,S.R
leg_s=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1))
def hd(b): return RH[I[b]]
LT={s:np.linalg.norm(hd(s+'LowerLeg')-hd(s+'UpperLeg')) for s in('Left','Right')};LS={s:np.linalg.norm(hd(s+'Foot')-hd(s+'LowerLeg')) for s in('Left','Right')}
leg_t=np.mean([LT[s]+LS[s] for s in LT]);sc=leg_t/leg_s;scv=np.array([cfg['leg'].get('hscale',sc),cfg['leg'].get('hscale',sc),sc])
full={'L':'Left','R':'Right'}
def hinge(par_rot,u,f,sgn):
    """joint hinge axis in the parent's local frame, estimated where the joint is flexed (stable when the limb is straight)"""
    c=np.cross(u,f);w=np.linalg.norm(c,axis=1);loc=np.einsum('nji,nj->ni',par_rot,c);k=w>np.percentile(w,40)
    a=unit((loc[k]).sum(0));return sgn*np.einsum('nij,j->ni',par_rot,a)
idx=np.arange(f0,f0+n)
T={}  # target global rotations
# ---- trunk: rotation of each captured segment relative to its own T pose, applied on our rest pose ----
def off(name): return rx(cfg.get('pitch',{}).get(name,0.0))
hipsR=R['hips'];tho=R['sp3']
_rv=list(cfg['ref_vals']) if 'ref_vals' in cfg else None;_rp=[]
def depitch(Rm,keep):   # remove the constant sagittal/lateral offset of the subject's neutral, keep the movement
    f=Ro.from_matrix(Rm[slice(*cfg['ref'])] if 'ref' in cfg else Rm).mean().as_euler('ZYX',degrees=True);f=np.array(_rv.pop(0)) if _rv else f;_rp.append([round(float(x),2) for x in f]);return Rm@Ro.from_euler('ZYX',[f[0]*bool(cfg.get('ref_yaw')),f[1],f[2]-keep],degrees=True).inv().as_matrix(),f
tr=cfg.get('trunk',dict(hips=0,tho=2,neck=4,head=2))
hipsR,mh=depitch(hipsR,tr['hips']);tho,mt=depitch(tho,tr['tho'])
neckR,_=depitch(R['neck1'] if S.kind=='cmu' else R['neck'],tr['neck']);headR,_=depitch(R['head'],tr['head'])
if 'ref' in cfg: print('ref_vals',json.dumps(_rp))
T['Hips']=hipsR@RR[I['Hips']]
for b,w in zip(('Spine','Chest','UpperChest'),cfg.get('trunk_w',(.30,.68,1.0))): T[b]=sl(hipsR,tho,np.full(len(tho),w))@RR[I[b]]
T['Neck']=neckR@RR[I['Neck']];T['Head']=headR@RR[I['Head']]
# ---- arms ----
def pelvis_fwd():   # horizontal forward direction of the pelvis
    l_=J['Lth']-J['Rth'];l_=l_*[1,1,0];return unit(np.c_[l_[:,1],-l_[:,0],l_[:,0]*0])
SRC={}
for s in'LR':
    F=full[s];u=J[s+'fa']-J[s+'ua'];f=J[s+'hand']-J[s+'fa'];h=hinge(R[s+'ua'],u,f,1)
    SRC[s]=dict(u=unit(u),f=unit(f),h=unit(h))
# ---------------- helper: secondary capture (100STYLE) phase-matched, for the joints CMU did not record ----------------
def heel_strikes(JJ,fp):
    from scipy.signal import find_peaks
    if SIDE:   # side step: feet farthest apart = phase 0, feet together = phase .5
        q=(JJ['Lft']-JJ['Rft'])[:,0];return {'L':find_peaks(q,distance=int(.35*fp),prominence=.12)[0],'R':find_peaks(-q,distance=int(.35*fp),prominence=.12)[0]}
    if TURN and JJ is J: fw_=pelvis_fwd();return {s:find_peaks(((JJ[s+'ft']-JJ['hips'])*fw_).sum(1),distance=int(.6*fp),prominence=.12)[0] for s in'LR'}
    return {s:find_peaks(-(JJ[s+'ft']-JJ['hips'])[:,1],distance=int(.6*fp),prominence=.12)[0] for s in'LR'}
HS0=heel_strikes(J,fps) if not cfg.get('still') else {'L':np.array([0,L]),'R':np.array([L//2])}
def phase(ev,t):   # continuous gait phase, L strike = integer, R strike = .5
    pts=sorted([(x,0) for x in ev['L']]+[(x,1) for x in ev['R']]);x=[p[0] for p in pts];ph=[pts[0][1]*.5+.5*i for i in range(len(pts))]
    return np.interp(t,x,ph)+np.where(t<x[0],(t-x[0])/(x[1]-x[0])*.5,0)+np.where(t>x[-1],(t-x[-1])/(x[-1]-x[-2])*.5,0)
AUX=None
if cfg.get('aux'):
    A=Src(cfg['aux']['src'],cfg['aux']['a'],cfg['aux']['b'],heading=side_heading(cfg['aux']['src'],cfg['aux']['a'],cfg['aux']['b'],0,cfg['aux']['b']-cfg['aux']['a']-1) if SIDE else face_heading(cfg['aux']['src'],cfg['aux']['a'],cfg['aux']['b'],0,cfg['aux']['b']-cfg['aux']['a']-1) if BACK else None);smooth(A,6);ea=heel_strikes(A.J,A.fps);pa=phase(ea,np.arange(A.n));lo=ea['L'][0];q0=pa[lo]
    AUX={}
    grid=np.linspace(0,1,101)
    for s in'LR':
        loc=np.einsum('nji,njk->nik',A.R['sp3'],A.R[s+'cla']);v=Ro.from_matrix(loc).as_rotvec();h=np.einsum('nji,njk->nik',A.R[s+'fa'],A.R[s+'hand']);hv=Ro.from_matrix(h).as_rotvec()
        out=[]
        for q in(v,hv):
            c=np.stack([np.interp(grid,pa-q0,q[:,i]) for i in range(3)],1);d=np.linspace(0,1,101)[:,None]*(c[-1]-c[0]);c=c-d;out.append(c-c.mean(0))
        AUX[s]=out
ph=phase(HS0,np.arange(S.n)) if AUX else np.zeros(S.n)
ENV=np.ones(S.n)
if cfg.get('aux_env'):   # starts and stops: the phase-matched shoulder/wrist motion fades with walking speed
    from scipy.ndimage import gaussian_filter1d as _g
    _v=_g(np.linalg.norm(np.gradient(J['hips'],axis=0)[:,:2],axis=1)*fps,.15*fps);ENV=np.clip((_v-.1)/(.8*np.percentile(_v,85)-.1),0,1);ENV=ENV*ENV*(3-2*ENV)
def aux(s,k): return ENV[:,None]*np.stack([np.interp(ph%1,np.linspace(0,1,101),AUX[s][k][:,i]) for i in range(3)],1) if AUX else np.zeros((S.n,3))
AR=cfg['arm']
for s in'LR':
    F=full[s];sg=1 if s=='L' else -1;c=SRC[s]
    a=aux(s,0)*AR.get('cla_gain',1.0)
    # clavicle: static depression/retraction (rest-pose compensation for a T-posed mesh) + captured protraction/elevation
    cl=ry(sg*AR['cla_dep'])@rz(-sg*AR['cla_pro'])   # T pose -> relaxed
    T[F+'Shoulder']=tho@Ro.from_rotvec(a).as_matrix()@cl@RR[I[F+'Shoulder']]
    # adduction/posture offsets in the thorax frame
    def th(v): return np.einsum('nji,nj->ni',tho,v)
    def wd(v): return np.einsum('nij,nj->ni',tho,v)
    Ab=ry(-sg*AR.get('abd'+s,0.0));Fx=rx(-AR.get('flex'+s,0.0))
    u=th(c['u']);h=th(c['h']);f=th(c['f'])
    M=Fx@Ab;u=u@M.T;h=h@M.T;f=f@M.T
    # frame-by-frame clearance for this body's wide hips: a little abduction plus a little external humeral rotation
    if AR.get('clear'):
        cz=np.load(AR['clear']);ii=(np.arange(S.n)-f0)%L;al=cz[s][ii];two='r'+s in cz;k=0 if two else AR.get('clear_rot',.35);rot=cz['r'+s][ii] if two else al*k;B1=ry(-sg*al*(1-k*.5));ap=lambda v:np.einsum('nij,nj->ni',B1,v)
        u,h,f=ap(u),ap(h),ap(f);Rh=Ro.from_rotvec(np.radians(sg*rot)[:,None]*unit(-u)).as_matrix();h=np.einsum('nij,nj->ni',Rh,h);f=np.einsum('nij,nj->ni',Rh,f)
    T[F+'UpperArm']=frame(wd(u),wd(h));T[F+'LowerArm']=frame(wd(f),wd(h))
    hv=aux(s,1)*AR.get('wrist_gain',1.0)
    fr=T[F+'LowerArm'];RL=RR[I[F+'LowerArm']].T@RR[I[F+'Hand']]   # rest relation forearm->hand
    pron=AR['pron'];tw=axr(Y_,np.full(len(fr),sg*pron))
    # captured wrist motion: roll about the forearm + flexion, expressed on our axes
    roll=np.degrees(hv[:,0])*sg
    wf=axr(X_,-AR['wflex']+np.degrees(hv[:,2])*-sg);wd_=axr(Z_,np.full(len(fr),-sg*AR['wdev']))
    T[F+'LowerArmTwist']=fr@axr(Y_,(sg*pron+roll)*.6)@(RR[I[F+'LowerArm']].T@RR[I[F+'LowerArmTwist']])
    T[F+'Hand']=fr@axr(Y_,sg*pron+roll)@RL@(RR[I[F+'Hand']].T@RR[I[F+'Hand']])@wd_@wf
    T[F+'ElbowHelper']=sl(T[F+'UpperArm'],T[F+'LowerArm'],np.full(len(fr),.5))
# ---- legs: hinge + foot orientation (rest-pose compensation: source flat foot <-> our flat rest foot) ----
def yawof(Rm): d=-Rm[:,:,1];return np.degrees(np.arctan2(d[:,0],-d[:,1]))
FOOT={};KH={}
for s in'LR':
    F=full[s];u=J[s+'sh']-J[s+'th'];f=J[s+'ft']-J[s+'sh'];KH[s]=hinge(R[s+'th'],u,f,-1)
    Rf=R[s+'ft'];sa=np.linalg.norm(np.gradient(J[s+'ft'],axis=0),axis=1)*fps;sp=np.linalg.norm(np.gradient(J[s+'toe'],axis=0),axis=1)*fps;fth=cfg.get('flat_thr',.12);flat=(sa<fth)&(sp<fth)
    Rm=Ro.from_matrix(Rf[flat]).mean().as_matrix();d=(J[s+'toe']-J[s+'ft'])[flat].mean(0);yaw=np.degrees(np.arctan2(d[0],-d[1]))
    if TURN:
        d_=J[s+'toe']-J[s+'ft'];yw=np.degrees(np.arctan2(d_[:,0],-d_[:,1]));Cal=Ro.from_matrix(np.einsum('nji,njk->nik',Rf[flat],rz(yw[flat]))).mean().as_matrix()
    else: Cal=Rm.T@rz(yaw)                          # source-foot local -> level foot frame
    Q=Rf@Cal;FOOT[s]=dict(Q=Q,yaw=yaw,flat=flat,pitch=np.degrees(np.arcsin(np.clip(-Q[:,2,1],-1,1))))  # + = toe up
    # toe bend relative to the foot
    d1=J[s+'toe']-J[s+'ft'];d2=J[s+'toeend']-J[s+'toe'];t=np.degrees(np.arcsin(unit(d2)[:,2])-np.arcsin(unit(d1)[:,2]));FOOT[s]['toe']=t-np.median(t[flat])
# ---------------- loop closure (spread over the two strides) ----------------
w=np.arange(n)/L
from scipy.ndimage import gaussian_filter1d as gf
_ds=np.minimum(np.arange(n),L-np.arange(n));_sw=np.exp(-(_ds/9.0)**2)
def seam(a):   # velocity continuity across the loop point: light cyclic smoothing only within ~10 frames of the seam
    b=gf(a[:L],6,axis=0,mode='wrap');b=np.concatenate([b,b[:1]]);k=_sw.reshape((-1,)+(1,)*(a.ndim-1));return a*(1-k)+b*k
def close(Rm):
    Rm=Rm[idx];e=Ro.from_matrix(Rm[0]@Rm[-1].T).as_rotvec();q=seam(Ro.from_rotvec(w[:,None]*e).as_matrix()@Rm);U,_,Vt=np.linalg.svd(q);return U@Vt
T={k:close(v) for k,v in T.items()}
Q={s:close(FOOT[s]['Q']) for s in'LR'};kh={s:KH[s][idx]+w[:,None]*(KH[s][idx[0]]-KH[s][idx[-1]]) for s in'LR'}
toeb={s:FOOT[s]['toe'][idx]+w*(FOOT[s]['toe'][idx[0]]-FOOT[s]['toe'][idx[-1]]) for s in'LR'}
def cpos(p,keepy=True):
    p=p[idx].copy();d=p[-1]-p[0]
    if keepy: d=d*([0,1,1] if SIDE else [1,0,1])
    p=p-w[:,None]*d;ramp=w[:,None]*(p[-1]-p[0]);return seam(p-ramp)+ramp
hp=cpos((J['Lth']+J['Rth'])/2);O=np.array([hp[0,0],hp[:,1].mean(),0]) if SIDE else np.array([hp[:,0].mean(),hp[0,1],0]);TV=np.zeros(3);TV[AX]=(hp[-1,AX]-hp[0,AX])*scv[AX];travel=abs(TV[AX])
hip_s=(hp-O)*scv*np.array([1,1,cfg['leg'].get('bob',1.0)]) if 'bob' not in cfg['leg'] else np.c_[((hp-O)*scv)[:,:2],((hp-O)[:,2].mean()+((hp-O)[:,2]-(hp-O)[:,2].mean())*cfg['leg']['bob'])*sc]
ank={s:(cpos(J[s+'ft'])-O)*scv for s in'LR'}
# the stride of both feet must equal the pelvis travel in the loop
for s in'LR': d=(ank[s][0,AX]-ank[s][-1,AX])+TV[AX];ank[s][:,AX]+=w*d
# ---------------- target foot geometry ----------------
def sole(F):
    k=(W[:,I[F+'Foot']]+W[:,I[F+'Toes']]>.5)&(V[:,2]<.05);v=V[k];wt=W[k][:,I[F+'Toes']]>.5;P=[];tt=[]
    for y in np.arange(v[:,1].min(),v[:,1].max(),.012):
        q=(v[:,1]>=y)&(v[:,1]<y+.012)
        if q.sum(): i=np.where(q)[0][v[q,2].argmin()];P.append([hd(F+'Foot')[0],v[i,1],v[i,2]]);tt.append(v[i,1]<hd(F+'Toes')[1])
        if q.sum() and cfg['leg'].get('edges'):   # inner and outer border of the sole, for side steps and rolled feet
            z0=v[q,2].min()
            for e_ in(v[q&(v[:,2]<z0+.012),0].min(),v[q&(v[:,2]<z0+.012),0].max()): P.append([e_,v[i,1],z0]);tt.append(v[i,1]<hd(F+'Toes')[1])
    return np.array(P),np.array(tt)
OUT={};EV={}
width=cfg['leg']['width'];mid=(hd('LeftUpperLeg')[0]+hd('RightUpperLeg')[0])/2
cyc=lambda a:np.mod(a,L)
def runs(m):   # cyclic runs of a boolean loop signal
    m=m[:L]
    if m.all(): return [(0,L)]
    st=[i for i in range(L) if m[i] and not m[i-1]];return [(i,next(k for k in range(1,L+1) if not m[(i+k)%L])) for i in st]
vthr_=cfg['leg'].get('vthr',.55)
HV=np.linalg.norm(np.gradient(hp,axis=0)[:,:2],axis=1)*fps;GAIT=np.zeros(n)   # 0 = standing or walking, 1 = running
if cfg.get('gait_mix'): _l,_h=cfg['gait_mix'];GAIT=np.clip((gf(HV,10)-_l)/(_h-_l),0,1);GAIT=GAIT*GAIT*(3-2*GAIT);vthr_=(vthr_+(cfg['leg']['vthr_run']-vthr_)*GAIT)
for s in'LR':
    F=full[s];a=ank[s];P,tt=sole(F);A0=hd(F+'Foot');B0=hd(F+'Toes');q=Q[s];pit=np.degrees(np.arcsin(np.clip(-q[:,2,1],-1,1)))
    vy=np.gradient(a,axis=0)*fps;  # source ankle velocity (scaled)
    # stance = from heel strike (ankle forward speed collapses after the toe-up peak) to toe off (toe tip leaves)
    tip=(cpos(J[s+'toe'])-O)*scv;tv=np.linalg.norm(np.gradient(np.r_[tip[:L],tip[:1]+TV],axis=0),axis=1)*fps;av=np.linalg.norm(vy,axis=1)
    st=np.minimum(av,tv)<vthr_;
    if 'toe_h' in cfg['leg']: st=st&(tip[:,2]-np.median(tip[FOOT[s]['flat'][idx],2])<cfg['leg']['toe_h'])   # a toe that is already in the air is not a stance
    rr=[r for r in runs(st) if r[1]>cfg['leg'].get('min_stance',.35)*fps];EV[s]=[]
    posR=q.copy();toe=np.zeros(n);pos=np.full((n,3),np.nan)
    stance=[]
    for(i0,ln) in rr:
        k=(i0+np.arange(ln))%L;p=pit[k];ff=next((i for i in range(ln) if (abs(p[i]) if cfg['leg'].get('toe_land') else p[i])<2.5),0);ho=ln-1
        while ho>0 and (abs(p[ho])>4.0 if BACK else p[ho]<-4.0): ho-=1   # walking backwards the foot leaves the floor by the heel
        EV[s].append((i0,ff,ho,ln));stance.append((i0,ln,ff,ho))
    OUT[s]=dict(st=stance,A0=A0,B0=B0,P=P,tt=tt,pit=pit)
# foot rotations: exact flat between foot-flat and heel-off, captured roll elsewhere
def smoothstep(x): x=np.clip(x,0,1);return x*x*(3-2*x)
for s in'LR':
    o=OUT[s];F=full[s];q=Q[s];flatw=np.zeros(L)
    for i0,ln,ff,ho in o['st']:
        for k in (range(-12,ln+14) if cfg['leg'].get('toe_land') else range(-2,ln+2)):
            fe=cfg['leg'].get('flat_ease',[5,10,6,12]);u=min(smoothstep((k-ff+fe[0])/fe[1]),smoothstep((ho+fe[2]-k)/fe[3]));flatw[(i0+k)%L]=max(flatw[(i0+k)%L],u)
    flatw=np.r_[flatw,flatw[0]];y=np.degrees(np.arctan2(-q[:,0,1],q[:,1,1]));y=np.unwrap(y,period=360)
    lev=rz(y*cfg['leg'].get('toeout_gain',1.0)+cfg['leg'].get('toeout_add',0)*(1 if s=='L' else -1))
    qg=lev@np.einsum('nji,njk->nik',rz(y),q);o['R']=sl(qg,lev,flatw)
    # boot correction (keyed): less toe-up at contact, heel leaves the floor a little earlier in terminal stance
    p=np.degrees(np.arcsin(np.clip(-o['R'][:,2,1],-1,1)));gp,gn=cfg['leg'].get('pitch_up',1.0),cfg['leg'].get('pitch_dn',1.0)
    mixp=.5+.5*np.tanh(p/9);gmix=gn+(gp-gn)*mixp;late=np.zeros(L)
    for i0,ln,ff,ho in o['st']:
        kx=[(ff+ho)//2,ho-4,ho+12,ln+2,ln+14];kv=[0,.35,1,.35,0];kx=[int(q) for q in np.maximum.accumulate(np.array(kx)+np.arange(5)*0)];kx=[kx[0]]+[max(kx[i],kx[0]+i) for i in range(1,5)];kx=sorted(set(kx));kv=kv[:len(kx)];c_=PchipInterpolator(kx,kv)
        for k in range(kx[0],kx[-1]+1): late[(i0+k)%L]=float(c_(k))
    late=np.r_[late,late[0]];o['R']=o['R']@rx(-((gmix-1)*p-cfg['leg'].get('heel_lift',0)*late))
    p=np.degrees(np.arcsin(np.clip(-o['R'][:,2,1],-1,1)))
    # toes: stay on the floor during push-off up to the boot's limit, relax in swing following the capture
    lim=cfg['leg'].get('toe_max',34);o['toe']=np.where(p<0,lim*(1-np.exp(p/lim)),0)
    sw=np.ones(L)
    for i0,ln,ff,ho in o['st']: sw[(i0+np.arange(ln))%L]=0
    from scipy.ndimage import gaussian_filter1d as gf
    sw=gf(sw,.03*fps,mode='wrap');sw=np.r_[sw,sw[0]];relax=cfg['leg'].get('toe_relax',.25)
    o['toe']=o['toe']*(1-sw*(1-relax));o['pitch']=p
    # rest-pose compensation: in the bind pose the boot stands ~4 deg toe-down with the heel 14 mm in the air; set the real sole flat
    ht=cfg['leg'].get('sole_tilt',4.0);o['R']=o['R']@rx(-ht);o['toe']=o['toe']-ht
def solepts(o,i):
    A0,B0,P,tt=o['A0'],o['B0'],o['P'],o['tt'];R_=o['R'][i];q=P-A0;b=B0-A0;tb=rx(-o['toe'][i]) if True else None
    q=np.where(tt[:,None],(P-B0)@tb.T+b,q);return q@R_.T     # relative to the ankle
for s in'LR':
    o=OUT[s];a=ank[s].copy();sg=1 if s=='L' else -1;pos=np.full((L,3),np.nan)
    a[:,0]=a[:,0]+mid;a[:,1]-=cfg['leg'].get('fwd'+s,0.0)
    c=np.mean([a[(i0+(ff+ho)//2)%L,0] for i0,ln,ff,ho in o['st']]);o['c']=c
    ends=[]
    for i0,ln,ff,ho in o['st']:
        pts=[solepts(o,(i0+k)%L) for k in range(ln)];z=-np.array([p[:,2].min() for p in pts]);rel=np.zeros((ln,3))
        # rolling without slipping: the lowest sole points (soft weights) are fixed on the floor
        for k in range(1,ln):
            m=(pts[k][:,2]+pts[k-1][:,2])/2;ww=np.exp(-(m-m.min())/.0015);ww/=ww.sum();d=(ww[:,None]*(pts[k-1]-pts[k])).sum(0);rel[k]=rel[k-1]+[d[0],d[1],0]
        m0=(ff+ho)//2;wrap=TV*((i0+m0)//L);anc=a[(i0+m0)%L]+wrap;rel=rel-rel[min(m0,ln-1)]
        tr_=np.c_[anc[0]+rel[:,0],anc[1]+rel[:,1],z];ends.append((i0,ln,tr_))
    o['ends']=ends;o['a']=a
# lateral placement: captured step-to-step variation kept, mean step width set for this body
sepx=OUT['L']['c']-OUT['R']['c'];ctr=(OUT['L']['c']+OUT['R']['c'])/2
for s in'LR':
    o=OUT[s];dx=(1 if s=='L' else -1)*cfg['leg'].get('side_add',0) if SIDE else (mid+(1 if s=='L' else -1)*width/2)-o['c'];a=o['a'];a[:,0]+=dx
    if TURN:   # wider stance along the pelvis' own left-right axis: constant while a foot is planted, moving only in swing
        a[:,0]-=dx;fw_=pelvis_fwd()[:L];lt_=np.c_[-fw_[:,1],fw_[:,0]];ad=(1 if s=='L' else -1)*cfg['leg'].get('side_add',0);lv=np.full((L,2),np.nan)
        for i0,ln,ff,ho in o['st']: lv[(i0+np.arange(ln))%L]=lt_[(i0+(ff+ho)//2)%L]
        k_=np.where(~np.isnan(lv[:,0]))[0]
        for j_ in(0,1): lv[:,j_]=np.interp(np.arange(L),k_,lv[k_,j_],period=L)
        sh_=lv*ad;a[:,:2]+=np.r_[sh_,sh_[:1]]
        for (i0,ln,t) in o['ends']: t[:,:2]+=sh_[(i0+ln//2)%L]
    else:
        for _,_,t in o['ends']: t[:,0]+=dx
    full_=np.zeros((L,3));a2=lambda i:a[i%L]+TV*(i//L)
    E_=o['ends'];m=len(E_)
    for j,(i0,ln,t) in enumerate(E_):
        for k in range(ln): full_[(i0+k)%L]=t[k]-TV*((i0+k)//L)
        i1,ln1,t1=E_[(j+1)%m];nx=i1+(L if (j+1)==m else 0);t1=t1+(TV if (j+1)==m else 0)
        s0=i0+ln-1;s1=nx;D=s1-s0
        # swing: captured path + Hermite blend of the residual at both ends (position and velocity continuous)
        e0=t[-1]-a2(s0);e1=t1[0]-a2(s1);v0=(t[-1]-t[-3])/2-(a2(s0)-a2(s0-2))/2;v1=(t1[2]-t1[0])/2-(a2(s1+2)-a2(s1))/2
        for k in range(1,D):
            x=k/D;h00=2*x**3-3*x**2+1;h10=x**3-2*x**2+x;h01=-2*x**3+3*x**2;h11=x**3-x**2
            Dv=min(D,cfg['leg'].get('vel_span',D))   # the speed difference at toe-off and landing dies out within vel_span frames
            if Dv<D: y_=min(k/Dv,1);h10=(y_*(1-y_)**2)*Dv/D;y_=min((D-k)/Dv,1);h11=-(y_*(1-y_)**2)*Dv/D
            full_[(s0+k)%L]=a2(s0+k)+h00*e0+h10*D*v0+h01*e1+h11*D*v1-TV*((s0+k)//L)
    o['ank']=np.r_[full_,full_[:1]+TV]
    # floor clearance in swing
    cl=np.array([solepts(o,i)[:,2].min()+o['ank'][i,2] for i in range(n)]);o['clear']=cl
    # the sole keeps a real clearance in swing (toe ~1.5 cm off the floor at mid swing), eased from toe-off and into contact
    want=np.zeros(L);mc=cfg['leg'].get('min_clear',.016)
    for j,(i0,ln,t) in enumerate(E_):
        s0=i0+ln-1;nx=(E_[(j+1)%m][0]+(L if (j+1)==m else 0));D=nx-s0
        c_=PchipInterpolator([0,.25*D,.5*D,.75*D,D],[0,mc,mc,mc*.9,0])
        for k in range(D+1): want[(s0+k)%L]=max(want[(s0+k)%L],float(c_(k)))
    up=np.maximum(want-cl[:L],0);ups=gf(up,4,mode='wrap');ups=np.maximum(ups,np.maximum(-cl[:L],0))*(want>0)+np.maximum(-cl[:L],0)*(want<=0);o['ank'][:,2]+=np.r_[ups,ups[0]]
# ---------------- pelvis height: match the captured knee flexion, never over-extend ----------------
hipoff={s:hd(full[s]+'UpperLeg')-(hd('LeftUpperLeg')+hd('RightUpperLeg'))/2 for s in'LR'}
kn_src={s:ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh'])[idx] for s in'LR'}
DR=np.einsum('nij,jk->nik',T['Hips'],RR[I['Hips']].T)
def knees(dz):
    c=hip_s.copy();c[:,0]+=mid;c[:,2]+=dz;K={}
    for s in'LR':
        H=c+np.einsum('nij,j->ni',DR,hipoff[s]);d=np.linalg.norm(OUT[s]['ank']-H,axis=1);a_,b_=LT[full[s]],LS[full[s]];K[s]=(d/(a_+b_),np.degrees(np.pi-np.arccos(np.clip((a_*a_+b_*b_-d*d)/(2*a_*b_),-1,1))),H)
    return K
kbias=cfg['leg'].get('knee_bias',0);best=min(np.arange(-.12,cfg['leg'].get('dz_max',.12),.002),key=lambda dz:sum(np.mean((np.maximum(K[1],0)-np.maximum(kn_src[s]+kbias,2))**2)+cfg['leg'].get('wreach',300)*np.mean(np.maximum(K[0]-.999,0)*100) for s,K in knees(dz).items()))+cfg['leg'].get('hip_dz',0)
K=knees(best);pel=hip_s.copy();pel[:,0]+=mid;pel[:,2]+=best
# soft drop where a leg would over-extend
mx=cfg['leg'].get('reach',.9955);need=np.zeros(n)
for s in'LR':
    H=K[s][2];A=OUT[s]['ank'];l=(LT[full[s]]+LS[full[s]])*mx;hor=np.linalg.norm((A-H)[:,:2],axis=1);zmax=A[:,2]+np.sqrt(np.maximum(l*l-hor*hor,1e-6));nd_=zmax-H[:,2]
    if cfg['leg'].get('swing_free'):   # in running only the planted foot may pull the pelvis down; a swinging foot adapts instead
        m_=np.zeros(L)
        for i0,ln,ff,ho in OUT[s]['st']: m_[(i0+np.arange(ln-cfg['leg'].get('to_free',3)))%L]=1
        m_=np.r_[m_,m_[0]];nd_=np.where(m_>0,nd_,0)
    need=np.minimum(need,nd_)
from scipy.ndimage import minimum_filter1d
nd=need[:L].copy();cur=np.zeros(L)
for _ in range(12):
    r_=np.minimum(nd-cur,0)
    if r_.min()>-2e-4: break
    cur=cur+1.15*gf(minimum_filter1d(r_,int(.05*fps),mode='wrap'),.045*fps,mode='wrap')
pel[:,2]+=np.r_[cur,cur[0]]
# single support: remove the small knee oscillation that millimetres of boot geometry cause near full extension,
# by correcting the pelvis height (the planted foot is not touched)
wt={}
for s in'LR':
    o_='R' if s=='L' else 'L';on=np.zeros(L);off_=np.zeros(L)
    for i0,ln,ff,ho in OUT[s]['st']: on[(i0+np.arange(ln))%L]=1
    for i0,ln,ff,ho in OUT[o_]['st']: off_[(i0+np.arange(ln))%L]=1
    wt[s]=gf(on*(1-off_),5,mode='wrap')
for _ in range(cfg['leg'].get('knee_smooth_it',6)):
    dz=np.zeros(L)
    for s in'LR':
        H=pel+np.einsum('nij,j->ni',DR,hipoff[s]);v=(OUT[s]['ank']-H)[:L];D=np.linalg.norm(v,axis=1);a_,b_=LT[full[s]],LS[full[s]]
        kn=np.pi-np.arccos(np.clip((a_*a_+b_*b_-D*D)/(2*a_*b_),-1,1));ks=gf(kn,cfg['leg'].get('knee_sigma',9),mode='wrap');Dt=np.sqrt(a_*a_+b_*b_+2*a_*b_*np.cos(ks));dz+=wt[s]*(Dt-D)/np.maximum(-v[:,2]/D,.5)
    dz=gf(dz,2.5,mode='wrap');pel[:,2]+=np.r_[dz,dz[0]]
if cfg['leg'].get('pz_smooth'): _z=gf(pel[:L,2],cfg['leg']['pz_smooth'],mode='wrap');pel[:,2]=np.r_[_z,_z[0]]
if cfg['leg'].get('swing_free'):
    for s in'LR':
        H=pel+np.einsum('nij,j->ni',DR,hipoff[s]);v=OUT[s]['ank']-H;D=np.linalg.norm(v,axis=1);l=(LT[full[s]]+LS[full[s]]);hi=l*.9985;lo=l*cfg['leg'].get('soft_lo',.965);x=(D-lo)/(hi-lo);D2=np.where(D>lo,lo+(hi-lo)*(1-np.exp(-np.maximum(x,0))),D)
        st_=np.zeros(L)
        for i0,ln,ff,ho in OUT[s]['st']: st_[(i0+np.arange(ln-3))%L]=1
        st_=gf(st_,cfg['leg'].get('soft_sig',2.5),mode='wrap');st_=np.clip(st_*1.0,0,1);st_=np.r_[st_,st_[0]];D2=D2*(1-st_)+np.minimum(D,hi)*st_
        A=H+v*(D2/D)[:,None]
        # landing and toe-off: ease the velocity change over a few frames (the planted part of the stance is not touched)
        sg_=cfg['leg'].get('ease_sig',4);core=np.zeros(L);e0_,e1_=cfg['leg'].get('ease_in',4),cfg['leg'].get('ease_out',4)
        for i0,ln,ff,ho in OUT[s]['st']: core[(i0+np.arange(e0_,ln-e1_))%L]=1
        core=gf(core,2,mode='wrap');ramp=np.outer(np.arange(n)/L,TV);B_=(A-ramp)[:L]
        for _ in range(cfg['leg'].get('ease_it',3)): B_=gf(B_,sg_,axis=0,mode='wrap')*(1-core[:,None])+B_*core[:,None]
        A=np.r_[B_,B_[:1]]+ramp;cl=np.array([solepts(OUT[s],i)[:,2].min()+A[i,2] for i in range(n)]);A[:,2]+=np.maximum(-cl,0);OUT[s]['ank']=A
pel_h={s:pel+np.einsum('nij,j->ni',DR,hipoff[s]) for s in'LR'}
for s in'LR':
    F=full[s];H=pel_h[s];A=OUT[s]['ank'];a_,b_=LT[F],LS[F];d=A-H;D=np.linalg.norm(d,axis=1);D=np.minimum(D,(a_+b_)*.9995);e=unit(d);x=(a_*a_-b_*b_+D*D)/(2*D);hh=np.sqrt(np.maximum(a_*a_-x*x,0))
    hx=kh[s];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);fwd=np.cross(hx,e);fwd*=np.sign(-(fwd[:,1:2])) if not TURN else np.sign((fwd*pelvis_fwd()[idx]).sum(1,keepdims=True));k=H+e*x[:,None]+fwd*hh[:,None]
    T[F+'UpperLeg']=frame(k-H,hx);T[F+'LowerLeg']=frame(A-k,hx);T[F+'KneeHelper']=sl(T[F+'UpperLeg'],T[F+'LowerLeg'],np.full(n,.5))
    T[F+'Foot']=OUT[s]['R']@RR[I[F+'Foot']];T[F+'Toes']=OUT[s]['R']@rx(-OUT[s]['toe'])@RR[I[F+'Toes']]
# ---------------- fingers: relaxed cascade, slightly different per hand ----------------
H_=cfg['hand'];H2_=cfg.get('hand_run')
for s in'LR':
    F=full[s];pr=F+'Hand'
    for fi,(nm,c) in enumerate(H_[s].items()):
        prev=T[pr];pb=pr
        if H2_: c=[x+(y-x)*GAIT for x,y in zip(c,H2_[s][nm])]
        for b,ang_ in zip((nm+x for x in(('Metacarpal','Proximal','Distal') if nm=='Thumb' else('Proximal','Intermediate','Distal'))),c):
            b=F+b;rel=RR[I[pb]].T@RR[I[b]];ab=H_.get('spread',{}).get(nm,0)*(1 if s=='L' else -1)
            m=(Ro.from_euler('xz',[-ang_,ab if b.endswith('Proximal') else 0],degrees=True).as_matrix() if nm!='Thumb' else Ro.from_euler('xyz',[-ang_,0,0],degrees=True).as_matrix()) if not H2_ else rx(-ang_)
            prev=prev@rel@m;T[b]=prev;pb=b
for b in('WeaponSocket_L','WeaponSocket_R'): p=N[par[I[b]]];T[b]=T[p]@(RR[I[p]].T@RR[I[b]])
# ---------------- FK -> heads ----------------
T['Root']=np.tile(RR[I['Root']],(n,1,1));rootp=np.outer(np.arange(n)/L,TV)
G=np.stack([T[b] for b in N],1);HD=np.zeros((n,len(N),3))
hc=(hd('LeftUpperLeg')+hd('RightUpperLeg'))/2
for i,b in enumerate(N):
    if b=='Root': HD[:,i]=rootp
    elif b=='Hips': HD[:,i]=pel+np.einsum('nij,j->ni',DR,RH[i]-hc)
    else: p=par[i];HD[:,i]=HD[:,p]+np.einsum('nij,jk,k->ni',G[:,p],RR[p].T,RH[i]-RH[p])
# foot position check
for s in'LR': print(s,'IK err mm',np.abs(HD[:,I[full[s]+'Foot']]-OUT[s]['ank']).max()*1000,'clear min mm',OUT[s]['clear'].min()*1000,'stances',EV[s],'knee src/tgt',kn_src[s].min().round(),kn_src[s].max().round(),K[s][1].min().round(),K[s][1].max().round())
print('tilt',tilt,'scale',sc,'travel',travel,'v',travel/L*fps,'dz',best,'drop',need.min(),'mean hips/tho',mh.round(1),mt.round(1))
# source, loop-closed and shifted, for the comparison figure
SJ={k:J[k][idx]-O for k in J};
_ts=np.array([0,0,0.]);_ts[AX]=hp[-1,AX]-hp[0,AX]
def cj(p):
    p=p[idx]-O;d=p[-1]-p[0]-_ts;return p-w[:,None]*d
np.savez(sys.argv[2],**{'ref_'+k:cj(J[k]) for k in J},**{'refR_'+k:close(R[k]) for k in('hips','sp3','head','Lft','Rft','Lhand','Rhand')},ref_travel=abs(_ts[AX]),TV=TV,ref_TV=_ts,names=N,G=G,H=HD,fps=fps,travel=travel,scale=sc,**{'src_'+k:v for k,v in SJ.items()},**{'srcR_'+k:R[k][idx] for k in R},ev=json.dumps({s:[[int(x) for x in e] for e in EV[s]] for s in'LR'}),hl=HS0['L']-f0,hr=HS0['R']-f0)
if 'dbg' in cfg or len(sys.argv)>3:
    for s in'LR':
        F=full[s];a,b,c=HD[:,I[F+'UpperLeg']],HD[:,I[F+'LowerLeg']],HD[:,I[F+'Foot']];k=ang(b-a,c-b);rs=np.linalg.norm(c-a,axis=1)/(LT[F]+LS[F]);hs=(J[s+'ft']-J[s+'th'])[idx];r0=np.linalg.norm(hs,axis=1)/leg_s
        print(s,'f:kneeS/kneeT reachS/T dyS*sc/dyT dzS/dzT')
        for f in range(0,min(n,132),6): print(f"{f}:{kn_src[s][f]:.0f}/{k[f]:.0f} {r0[f]:.2f}/{rs[f]:.2f} {hs[f,1]*sc:.2f}/{(c-a)[f,1]:.2f} {hs[f,2]*sc:.2f}/{(c-a)[f,2]:.2f}",end=' | ')
        print()
    sys.exit();print('leg',leg_s,leg_t,'src thigh/shank',np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)),np.median(np.linalg.norm(J['Lft']-J['Lsh'],axis=1)),LT,LS,'src hipH',J['Lth'][:,2].mean(),'ank',np.median(J['Lft'][FOOT['L']['flat'],2]))
    for s in'LR': print(s,'sole',[(round(float(p[1]-OUT[s]['A0'][1]),3),round(float(p[2]),3)) for p in OUT[s]['P']],'pitch@HS',[round(float(OUT[s]['pitch'][(e[0])%L]),1) for e in EV[s]],'max',OUT[s]['pitch'].max().round(1),OUT[s]['pitch'].min().round(1),'yaw',FOOT[s]['yaw'])
