"""hand distance forward of the chest: peaks = bangs. cd_hits.py take:f0:f1 ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
for j in sys.argv[1:]:
    i,a,b=j.split(':');a,b=int(a),int(b);S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,16);J=S.J;q=slice(a,min(b,S.n))
    l=unit(((J['Lth']-J['Rth'])[q].mean(0))*[1,1,0]);fw=np.array([l[1],-l[0],0]);fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));o=J['hips'][q].mean(0)
    for s in'LR':
        h=J[s+'hand'][q]-o;d=h@fw;v=np.gradient(d)*120;pk,_=find_peaks(d,prominence=.02);print(i,s,' '.join(f"{a+p}(d{d[p]:.2f} z{h[p,2]+o[2]-fl:.2f} v{v[max(0,p-14):p+1].max():.1f} ret{(d[p]-d[max(0,p-45):p+1].min())*100:.0f}cm)" for p in pk))
