"""second opinion on arms inside the body: a vertex counts only if most rays say that it is inside, over the whole mesh but that arm.  hr_dentro.py "NN .." """
import sys,json;sys.path.insert(0,'/home/claude/scripts');import bpy
from hr_press import *
DI=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))];B='/home/claude/work/V2/heridos/'
def ins(t,p):
    v=0
    for d in DI:
        o=Vector(p);n=0
        for _ in range(24):
            h=t.ray_cast(o,d,3.)
            if h[0] is None: break
            n+=1;o=h[0]+d*1e-4
        v+=n%2
    return v>=4
for n in sys.argv[1].split():
    T=target(n);T.path=f'{HW}{n}/rig.npz' if n!='01' else '/home/claude/work/FC/rig.npz';P=Press(T);o=[]
    for c in('Injured_Idle','Injured_Walk','Injured_Enter','Injured_Exit','Injured_Walk_Start','Injured_Stumble','Limp_Walk','Limp_Run'):
        d=np.load(f'{B}H/{n}/cmp/{c}.npz');G,H=d['G'].astype(float),d['H'].astype(float)
        for k in'LR':
            w=(0,0)
            for f in np.linspace(0,len(G)-1,5 if 'E' not in c else 9).astype(int):
                pp=P.skin(G[f],H[f]);t,_=P.tree(pp,{k});vs=np.r_[P.handv[k][::3],P.forev[k][::2]];q=sorted((t.find_nearest(Vector(pp[i]))[3] for i in vs if ins(t,pp[i])),reverse=True);w=max(w,(round(q[2]*1000) if len(q)>2 else 0,int(f)))
            if w[0]>12: o.append(f'{c}.{k} {w[0]}mm@{w[1]}')
    print(n,o,flush=True)
