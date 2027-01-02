"""swings of a hand in the captures: peaks of hand speed relative to the chest, with direction in the frame of the pelvis. kn_scan.py vmin take..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
from multiprocessing import Pool
def go(a):
    i,vm=a;S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,16);J=S.J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));o=[f'## {i} n={S.n} {S.fps}fps']
    l=J['Lua']-J['Rua'];l=unit(l*[1,1,0]);fw=np.stack([l[:,1],-l[:,0],0*l[:,0]],-1);lp=unit((J['Lth']-J['Rth'])*[1,1,0])
    for s in'LR':
        r=J[s+'hand']-J['hips'];v=np.gradient(r,axis=0)*S.fps;sp=np.linalg.norm(v,axis=1);pk,_=find_peaks(sp,height=vm,distance=14);q=[]
        for p in pk: d=v[p]/sp[p];rr=J[s+'hand'][p]-J['sp3'][p];q.append(f"{p}:v{sp[p]:.1f} izq{d@l[p]:+.1f} ad{d@fw[p]:+.1f} z{d[2]:+.1f} h{J[s+'hand'][p,2]-fl:.2f} al{rr@fw[p]:.2f}")
        o.append(f' {s} '+' | '.join(q))
    return '\n'.join(o)
if __name__=='__main__':
    with Pool(2) as P:
        for o in P.imap(go,[(i,float(sys.argv[1])) for i in sys.argv[2:]]): print(o)
