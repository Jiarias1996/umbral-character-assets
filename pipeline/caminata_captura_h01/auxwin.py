import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
f,w=sys.argv[1],int(sys.argv[2]);S=Src(f,heading=np.array([0,-1,0.]));h=S.J['hips'];lat=S.J['Lth']-S.J['Rth'];y=np.unwrap(np.arctan2(lat[:,1],lat[:,0]));R=[]
for a in range(330,S.n-w-10,10):
    q=slice(a,a+w);d=(h[a+w]-h[a])[:2]/w*60;m=y[q].mean();vl=d@[np.cos(m),np.sin(m)];vf=d@[np.sin(m),-np.cos(m)];path=h[q,:2]-h[a,:2];n_=np.array([-d[1],d[0]])/max(np.linalg.norm(d),1e-6);R.append((np.ptp(y[q])*57.3+np.ptp(path@n_)*100,a,vl,vf,np.ptp(y[q])*57.3))
R.sort();seen=[]
for r in R:
    if np.hypot(r[2],r[3])<.3 or any(abs(r[1]-s)<w for s in seen): continue
    seen.append(r[1]);print('a',r[1],'vlat %.2f vfr %.2f yaw %.0f score %.0f'%(r[2],r[3],r[4],r[0]))
    if len(seen)>8: break
