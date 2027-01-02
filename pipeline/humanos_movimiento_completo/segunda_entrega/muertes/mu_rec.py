"""recipes of death. rec(tipo, estilo, g) -> (G,H of the captured start, spec).  g: random generator of the seed"""
from mu_sim import *
import functools
@functools.lru_cache(None)
def CL(nm): return clip(nm)
SRC='/home/claude/work/V2/muertes/'
def pre(nm):
    """captured start on this body: a clip that already exists, or one of the new step bases carried to this body (mu_pase.py)"""
    p=f'{SRC}pase_ok/{MUN}/{nm}.npz';return CL(p if os.path.exists(p) else nm)
def part(nm,f,names):
    """local rotations of some bones in frame f of a clip: goal for the muscles"""
    G,H=pre(nm);f=int(f*(len(G)-1)) if isinstance(f,float) else f;L=LOC(G[f:f+1])[0];return {b:L[I[b]] for b in names}
ARM=lambda s:[s+x for x in('Shoulder','UpperArm','LowerArm','Hand')]
TRU=['Spine','Chest','UpperChest','Neck','Head'];LEG=lambda s:[s+x for x in('UpperLeg','LowerLeg','Foot','Toes')]
def _codo(o,s,d,x=0,y=0):
    b=s+'LowerArm';o[b]=o[b]@Ro.from_euler('x',d,degrees=True).as_matrix();b=s+'UpperArm';sg=1 if s=='Left' else -1;p=RR[I[s+'Shoulder']];o[b]=p.T@Ro.from_euler('xy',[-x,-sg*y],degrees=True).as_matrix()@p@o[b];return o
def vientre(s): return _codo(part('Scared_Idle',.35,ARM(s)),s,-6,-4,0)        # hand on the belly
def pecho(s): return _codo(part('Scared_Idle',.35,ARM(s)),s,24,6,12)         # hand on the breastbone
def abrazo(s): return part('Scared_Idle',.35,ARM(s))
def cubre(s): return part('Cower_Idle',60,ARM(s))
def piso(s): return part('GetUp_Front',.36,ARM(s))           # palms to the floor in front
def atras(s): return part('GetUp_Back',.36,ARM(s))
def flexa(d,z=0,r=0):
    """trunk goal: rest plus d degrees of forward bend shared by the spine (negative: arched), z turn, r side bend"""
    o={}
    for b,w in zip(TRU,(.3,.3,.25,.1,.05)): p=PARD[b];o[b]=RR[I[p]].T@Ro.from_euler('zxy',[z*w,d*w,r*w],degrees=True).as_matrix()@RR[I[b]]
    return o
def bend(o,**k): o=dict(o);o.update(k);return o
def leg(s,hip,knee,foot=0,ab=4,tw=5):
    """leg goal by angles: hip flexion, knee, ankle (+ toes up), abduction, turn out"""
    sg=1 if s=='Left' else -1;X=lambda a:Ro.from_euler('x',a,degrees=True).as_matrix();u,l,f=I[s+'UpperLeg'],I[s+'LowerLeg'],I[s+'Foot'];Gu=Ro.from_euler('z',sg*tw,degrees=True).as_matrix()@Ro.from_euler('y',-sg*ab,degrees=True).as_matrix()@X(-hip)
    return {s+'UpperLeg':RR[I['Hips']].T@Gu@RR[u],s+'LowerLeg':RR[u].T@X(knee)@RR[l],s+'Foot':RR[l].T@X(-foot)@RR[f]}
def tone(k=.15,kd=.07,c=.3,t=.35,a=.35,n=.35,resto=.03,lado='L',cuerda=None):
    """when each part gives way, in seconds after the hand-over: k knees (kd later the second one), c hips, t trunk, a arms, n neck"""
    o='R' if lado=='L' else 'L';e=.10
    return {'ro'+lado:[(max(k-.05,0),1),(k+e,resto)],'ro'+o:[(max(k+kd-.05,0),1),(k+kd+e,resto)],'ca':[(max(c-.1,0),1),(c+.18,resto*1.3)],'to':[(max(k-.05,0),1),(k+.25,.05)],'tr':[(max(t-.15,0),1),(t,.45),(t+.4,.06)],'ne':[(max(n-.15,0),.8),(n+.15,.05)],'ar':[(max(a-.2,0),1),(a+.25,.05)],'el':[(max(a-.15,0),1),(a+.35,.05)],'mu':[(0,1),(a+.3,.06)]}
def fin(sp,g,**k): sp['dur']=sp.get('dur',2.3)+.6;sp.setdefault('seed',int(g.integers(1e6)));sp.setdefault('ruido',.5);sp.update(k);return sp
U=lambda g,a,b:float(g.uniform(a,b))
def blow(g,f,yaw=0,b='UpperChest',up=0,of=(0,0,0),ms=18):
    """f N s for 75 kg, pushing towards yaw (0: forward, 180: backwards, 90: to its left)"""
    a=np.radians(yaw+g.normal()*6);return (0,ms,b,(np.sin(a)*f,-np.cos(a)*f,up),of)
