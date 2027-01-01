import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from scipy.spatial.transform import Rotation as Ro
for a in sys.argv[1:]:
    i,f,L=a.split(':');f=int(f);L=int(L);S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));lat=(S.J['Lth']-S.J['Rth'])[f:f+L].mean(0);y=np.arctan2(lat[1],lat[0]);Z=Ro.from_euler('z',-y).as_matrix();o=a
    for k in('hips','sp1','sp3','neck1','head'): e=Ro.from_matrix(Z@S.R[k][f:f+L]).mean().as_euler('ZYX',degrees=True);o+=f"  {k} {e[2]:.0f}/{e[1]:.0f}"
    print(o)
