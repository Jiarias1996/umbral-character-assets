"""knee strikes / wild punches scan"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));J=S.J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));smooth(S,16);J=S.J;o=[]
    for s in'LR':
        z=J[s+'sh'][:,2]-J['hips'][:,2];v=np.linalg.norm(np.gradient(J[s+'sh'],axis=0),axis=1)*120;e=np.linalg.norm(J[s+'ft']-J[s+'th'],axis=1)/np.median(np.linalg.norm(J[s+'sh']-J[s+'th'],axis=1)+np.linalg.norm(J[s+'ft']-J[s+'sh'],axis=1))
        for p in find_peaks(z,height=-.08,distance=30)[0]:
            a=slice(max(0,p-20),p+12)
            if e[a].max()<.86 : o.append((round(float(v[max(0,p-20):p+1].max()),1),f'{i} rodilla {s} {p} z {z[p]:.2f} v {v[max(0,p-20):p+1].max():.1f} ext {e[a].max():.2f}'))
    return o
if __name__=='__main__':
    o=[]
    for i in sys.argv[1:]: o+=go(i)
    print('\n'.join(t for _,t in sorted(o,reverse=True)[:25]))
