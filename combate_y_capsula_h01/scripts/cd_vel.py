"""detalle de un golpe: cd_vel.py toma:f0:f1:paso[:lado] -> adelante, altura, lateral de la mano respecto del pecho/piso y velocidades (direccion = pelvis media)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
for j in sys.argv[1:]:
    i,a,b,st,*r=j.split(':');a,b,st=int(a),int(b),int(st);S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,16);J=S.J;q=slice(a,min(b,S.n));l=unit(((J['Lth']-J['Rth'])[q].mean(0))*[1,1,0]);fw=np.array([l[1],-l[0],0]);fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));sc=.843/1.0
    for s in (r[0] if r else 'LR'):
        k='toe' if len(r)>1 else 'hand';h=J[s+k]-J['hips']*[1,1,0];v=np.gradient(J[s+k],axis=0)*120;print(i,s,' '.join(f"{f}:{h[f]@fw:.2f}/{h[f,2]-fl:.2f}/{h[f]@l:+.2f} v{v[f]@fw:.1f},{v[f,2]:.1f}|" for f in range(a,min(b,S.n-1),st)))
