"""Add_Hit_Front / Back / Left / Right: additive reactions of the upper body (rest x delta, same format as N/capas). Hand keys, no capture. gp_add.py"""
from gp_build import *
REF=np.load(W+'N/capas/Add_Pistol_Aim_Fire.npz',allow_pickle=True);HU=list(REF['huesos']);n=61;G0=REF['G'][0];H0=REF['H'][0];LR=LOC(G0[None])[0]
# the trunk takes the blow at once (peak 33 ms), the head stays behind and whips 50 ms later, one small overshoot, settled at .5 s
def K_(a,t=(0,4,9,20,33,46,60),v=(0,1,.82,.3,-.1,.02,0)): return [(i,a*x) for i,x in zip(t,v)]
def head(a): return K_(a,(0,3,10,19,31,44,60),(0,-.75,.7,.45,-.12,.03,0))
def late(a): return K_(a,(0,3,9,18,32,46,60),(0,.1,1,.55,-.12,.02,0))
SH=('Left','Right')
def add(nm,x=0,y=0,z=0):     # the arms and the shoulders get no rotation of their own: both hands stay exactly on the weapon and go with the chest
    G=np.repeat(IG[:1],n,0);ov=[('torso','x',K_(x)),('torso','y',K_(y)),('torso','z',late(z)),('head','x',head(x*1.1+ (2 if x==0 else 0))),('head','y',head(y*1.1)),('head','z',late(-z*.7)),
        ]
    G=overlay(G,[o for o in ov if any(k[1] for k in o[2])]);L=LOC(G)
    D=tr(IL)[None]@L;D[:,[i for i,b in enumerate(N) if b not in HU]]=np.eye(3);D[[0,-1]]=np.eye(3);Lc=LR[None]@D;G=GLO(Lc);G[:,0]=G0[0];H=FK(G,np.repeat(H0[None,1],n,0),np.repeat(H0[None,0],n,0));assert np.abs(H[0]-H0).max()<1e-4 and np.abs(G[0]-G0).max()<1e-4,(np.abs(H[0]-H0).max(),np.abs(G[0]-G0).max())
    np.savez_compressed(W+f'GP/capas/{nm}.npz',names=np.array(N),G=G,H=H,fps=120.,TV=np.zeros(3),travel=0.,huesos=np.array(HU),aditiva=1,slide=np.zeros(n))
    a=np.degrees(Ro.from_matrix(D.reshape(-1,3,3)).magnitude()).reshape(n,-1);print(nm,'s',(n-1)/120,'max grados',round(a.max(),1),'hombro sube cm',[round(float((FK(G,np.repeat(H0[None,1],n,0),np.zeros((n,3)))[:,I[F+'UpperArm'],2]-H0[I[F+'UpperArm'],2]).max()*100),1) for F in SH])
if __name__=='__main__':
    import os;os.makedirs(W+'GP/capas',exist_ok=True)
    add('Add_Hit_Front',x=-11,z=4);add('Add_Hit_Back',x=11,z=-4);add('Add_Hit_Left',y=-10,z=-7);add('Add_Hit_Right',y=10,z=7)
