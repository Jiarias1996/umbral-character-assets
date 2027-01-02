"""last step: rotations exactly orthonormal and the end frames exactly those of the pose they join (within a hair already): rewrites CR/cmp"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
import glob
S,R='Capsule_Sad_','Capsule_Rest_'
def orth(G): u,_,v=np.linalg.svd(G);return u@v
def w_(f,d,G,P,root):
    x={k:d[k] for k in d if k not in('names','G','H','fps','travel','TV')};save(f,G,P,root,**x)
ref={'Idle':(orth(IG[0]),IH[0,1])}
L=[S+'Sit_Idle',S+'Stand_Idle',S+'Sit_Glass_Idle',S+'Pace_L',S+'Pace_R',S+'Pace_Line',R+'Idle',R+'Pace',R+'Pace_Tight']
fs=[OUT+k+'.npz' for k in L if os.path.exists(OUT+k+'.npz')];fs+=[f for f in sorted(glob.glob(OUT+'Capsule*.npz')) if f not in fs];worst=(0,0,'')
for f in fs:
    k=os.path.basename(f)[:-4];d=dict(np.load(f));G=orth(d['G'].astype(float));r=d['H'][:,0].astype(float);P=d['H'][:,1].astype(float)
    if 'suelas' in sys.argv and not any(x in k for x in('Sit','Stand_Up','Give','Glass','Loop')): print(k);G=soles(G,P)
    if k in L: G[-1]=G[0];P[-1]=P[0]-r[0]+r[-1];ref[k]=(G[0].copy(),P[0]-r[0])
    else:
        for e in(0,-1):
            b=None
            for nm,(g,p) in ref.items():
                a=hipyaw(G[e][None])[0]-hipyaw(g[None])[0];M=Rz(np.array([a]))[0];q=M@g;q[0]=np.eye(3);x=np.degrees(Ro.from_matrix(tr(G[e][1:])@q[1:]).magnitude()).max();y=np.linalg.norm(P[e]-r[e]-M@p)*1000
                if b is None or x+y<b[0]: b=(x+y,x,y,nm,q,M@p+r[e])
            if b[1]<.1 and b[2]<1: G[e],P[e]=b[4],b[5];worst=max(worst,(b[1],b[2],k))
            else: print('OJO',k,e,b[3],round(b[1],3),round(b[2],2))
    if k.startswith(S+'Sit_') and 'Down' not in k and 'Glass' not in k or k.startswith(S+'Stand_Up'): d['cap0']=np.array([0,.32,0.])        # where Sit_Down leaves her when it starts at the centre (SITBACK of cr_sad)
    w_(f,d,G,P,r)
print('clips',len(fs),'mayor ajuste en un extremo (grados, mm)',worst)
