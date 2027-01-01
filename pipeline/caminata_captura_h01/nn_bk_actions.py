"""fire, pump and reload while moving. The legs, the pelvis and the travel are the ones of the aiming loop, frame by frame; the standing action
(arma_actions.py) is built on the moving trunk, so the weapon keeps the damped bounce of the loop. Each clip is a whole number of loops and its
first and last poses are the ones of the loop.    bk_actions.py outdir [clip,clip]
Also the layers: the standing actions with the list of bones (spine and up) that an engine may play over any aiming movement."""
import sys,os;sys.path.insert(0,'/home/claude/scripts');from nn_bk_arma import *
_a=sys.argv;sys.argv=['x'];import arma_actions as AA;sys.argv=_a
class D_(dict):
    files=property(lambda s:list(s))
class Loops(Base):
    """m turns of a loop"""
    def __init__(s,n,m):
        b=Base(n);l=b.L-1;t=np.arange(m*l+1);i=t%l;k=t//l;i[-1],k[-1]=l,m-1;s.n=n;s.L=len(t);s.TV=b.TV*m;s.turn=0.
        for q in('G','T0','Hp','yt','yp','lt','lp','zt','lz','root'): setattr(s,q,np.asarray(getattr(b,q))[i])
        s.H=b.H[i]+k[:,None,None]*b.TV;s.d=D_(fps=120.,TV=s.TV,travel=float(np.abs(s.TV).max()))
class Part(Base):
    def __init__(s,b,a,n):
        for q in('G','H','T0','Hp','yt','yp','lt','lp','zt','lz','root'): setattr(s,q,getattr(b,q)[a:a+n+1])
        s.n=b.n;s.L=n+1;s.TV=b.TV;s.turn=0.;s.d=b.d
MOV={'Walk':(1,1),'Walk_Back':(1,1),'Strafe_Left':(2,1),'Strafe_Right':(2,1),'Stealth':(2,1)}   # loops for the reload, loops for the shot
ACTS={'Pistol_Aim':{'Reload':['Pistol_Aim_Reload'],'Fire':['Pistol_Aim_Fire']},'Shotgun_Aim':{'Load':['Shotgun_Aim_Load'],'Fire_Pump':['Shotgun_Aim_Fire','Shotgun_Aim_Pump']}}
def bake(w,n,act):
    m=MOV[n][0 if act in('Reload','Load') else 1];b=Loops(n,m);G,H,_=pose(b,stance(b,w));N_=b.L;x=dict(slide=np.zeros(N_));a=0;mk=[];inf={}
    for nm in ACTS[w][act]:
        box={}
        def M(k,a=a): box['n']=k;return Part(b,a,k)
        AA.Mixed=M;p,o,e=AA.make(nm);g,h,i=pose(p,o);k=box['n'];q=slice(a,a+k+1);err=max(np.abs(g[[0,-1]]-G[[a,a+k]]).max(),np.abs(h[[0,-1]]-H[[a,a+k]]).max());G[q],H[q]=g,h;mk.append([nm,a,k]);inf.update({u:max(v,inf.get(u,0)) if isinstance(v,float) else v for u,v in i.items()});inf['union']=max(inf.get('union',0),float(err))
        if 'slide' in e: x['slide'][q]=e['slide']
        if 'obj' in e:
            x['obj']=e['obj'];x['objR']=np.tile(np.eye(3),(N_,1,1));x['objP']=np.zeros((N_,3));x['objV']=np.zeros(N_,bool);x['objR'][q],x['objP'][q],x['objV'][q]=e['objR'],e['objP'],e['objV']
        a+=k
    if 'Load' not in act and act!='Fire' and act!='Fire_Pump': x.pop('slide') if not x['slide'].any() else 0
    return b,G,H,{k:v for k,v in x.items() if k!='slide' or np.any(v)},mk,inf
if __name__=='__main__':
    out=sys.argv[1];flt=sys.argv[2].split(',') if len(sys.argv)>2 else None;os.makedirs(out,exist_ok=True);ev={}
    for w in ACTS:
        for act in ACTS[w]:
            for n in MOV:
                k=f'{w}_{n}_{act}'
                if flt and k not in flt: continue
                b,G,H,x,mk,i=bake(w,n,act);save(f'{out}/{k}.npz',b,G,H,acciones=json.dumps(mk),**x);print(k,b.L-1,mk,{a:(round(v,3) if isinstance(v,float) else v) for a,v in i.items()},flush=True)
