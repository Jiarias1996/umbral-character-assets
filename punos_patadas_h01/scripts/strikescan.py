"""every punch and kick of the captures: strikescan.py take...  (hand: reach from the shoulder / arm length; foot: height over the hip line)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
from multiprocessing import Pool
def go(i):
    out=[]
    try: S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]))
    except Exception as e: return [f'{i} ERR {e}']
    J=S.J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));smooth(S,18);J=S.J;dt=S.fps;ht=np.percentile(J['headend'][:,2],95)-fl;out.append(f'## {i} n={S.n} {S.fps}fps alto={ht:.2f}')
    for s in'LR':
        al=np.median(np.linalg.norm(J[s+'fa']-J[s+'ua'],axis=1)+np.linalg.norm(J[s+'hand']-J[s+'fa'],axis=1))
        rel=J[s+'hand']-J['sp3'];v=np.linalg.norm(np.gradient(rel,axis=0),axis=1)*dt;e=np.linalg.norm(J[s+'hand']-J[s+'ua'],axis=1)/al;ev=np.gradient(e)*dt*al
        pk,_=find_peaks(e,height=.8,prominence=.18,distance=18)
        r=[]
        for p in pk:
            a=max(0,p-30);vm=ev[a:p+1].max();dz=(J[s+'hand'][p]-J[s+'ua'][p]);
            if vm>2.2 and dz[2]>-.35*al: r.append(f"{p}(v{vm:.1f} e{e[p]:.2f} z{J[s+'hand'][p,2]-fl:.2f})")
        if r: out.append(f' puño {s}: '+' '.join(r))
        lg=np.median(np.linalg.norm(J[s+'sh']-J[s+'th'],axis=1)+np.linalg.norm(J[s+'ft']-J[s+'sh'],axis=1));z=J[s+'ft'][:,2]-fl;e=np.linalg.norm(J[s+'ft']-J[s+'th'],axis=1)/lg;v=np.linalg.norm(np.gradient(J[s+'ft']-J['hips'],axis=0),axis=1)*dt
        pk,_=find_peaks(z,height=.45,prominence=.25,distance=25);r=[]
        for p in pk: a,b=max(0,p-25),p+25;r.append(f"{p}(v{v[a:b].max():.1f} e{e[a:b].max():.2f} z{z[p]/lg:.2f}lg)")
        if r: out.append(f' patada {s}: '+' '.join(r))
    return out
if __name__=='__main__':
    with Pool(4) as P:
        for o in P.imap(go,sys.argv[1:]): print('\n'.join(o))
