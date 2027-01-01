"""joins of the armed fast exits with the armed loops already delivered. rs_armjoin.py"""
import os,sys;os.environ['W_']='/home/claude/work/RS/W/';sys.path.insert(0,'/home/claude/scripts');sys.argv=['x'];from rs_arma import *
O='/home/claude/work/P/arm/';D='/home/claude/work/RS/arm/';ang=lambda A,B:np.degrees(Ro.from_matrix((tr(A)@B)).magnitude());sk=[i for i,n in enumerate(N) if n!='Root'];B='UpperChest Head LeftUpperArm LeftLowerArm LeftHand RightUpperArm RightLowerArm RightHand'.split()
def frame(w,a):
    b,f=(a.split('@')+['0'])[:2];d=np.load(f'{O}{w}_{b}.npz');f=int(f);TV=np.array(d['TV']) if 'TV' in d.files else np.array([0,-float(d['travel']),0]);return d['G'][f],d['H'][f]-TV*f/(len(d['G'])-1)-d['H'][0,0]
R=[]
for w in('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim'):
    for n in NEW:
        if w.endswith('Aim') and n in RUNW: continue
        d=np.load(f'{D}{w}_{n}.npz');G,H=d['G'],d['H'];y=float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0.;Z=E('z',-y)
        for (g,h),a in(((G[0],H[0]-H[0,0]),ENDS[n][0]),((Z@G[-1],(H[-1]-H[-1,0])@Z.T),ENDS[n][1])): A,q=frame(w,a);R.append((float(np.abs(h-q)[1:].max()*1000),float(ang(g[sk],A[sk]).max()),f'{w}_{n}',a))
        v=ang(G[:-1].reshape(-1,3,3),G[1:].reshape(-1,3,3)).reshape(len(G)-1,-1);ac=(np.abs(np.diff(v,axis=0))*14400)[:,[I[x] for x in B]].max()
        if ac>9000: print('aceleracion alta',w,n,round(float(ac)))
print(len(R),'empalmes, peor',max(R)[:2],max(R)[2:],'giro',round(max(x[1] for x in R),4))
