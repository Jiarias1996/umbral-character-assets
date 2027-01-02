"""all captures: strongest hand swings by kind, as if done with the right hand (L takes mirrored). rel. to the pelvis"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
from multiprocessing import Pool
import glob,os
def go(i):
    try: S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]))
    except Exception: return []
    smooth(S,16);J=S.J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));r0=[]
    l=J['Lua']-J['Rua'];l=unit(l*[1,1,0]);fw=np.stack([l[:,1],-l[:,0],0*l[:,0]],-1);hv=np.linalg.norm(np.gradient(J['hips'],axis=0),axis=1)*S.fps
    for s in'LR':
        r=J[s+'hand']-J['hips'];v=np.gradient(r,axis=0)*S.fps;sp=np.linalg.norm(v,axis=1);pk,_=find_peaks(sp,height=2.6,distance=20)
        for p in pk:
            d=v[p]/sp[p];a=d@l[p]*(1 if s=='R' else -1);b=d@fw[p];c=d[2];k=max((('in',a),('out',-a),('fwd',b),('up',c),('down',-c)),key=lambda x:x[1])
            if k[1]<.62: continue
            e=min(p+12,S.n-1);r0.append((k[0],sp[p],f"{i}{s} {p} v{sp[p]:.1f} in{a:+.1f} ad{b:+.1f} z{c:+.1f} h{J[s+'hand'][p,2]-fl:.2f} al{(J[s+'hand'][e]-J['sp3'][e])@fw[e]:.2f} cad{hv[p]:.1f}",J[s+'hand'][p,2]-fl,(J[s+'hand'][e]-J['sp3'][e])@fw[e]))
    return r0
if __name__=='__main__':
    T=[os.path.basename(f)[:-4] for f in sorted(glob.glob('/home/claude/mocap/cmu/*.bvh'))];R=[]
    with Pool(2) as P:
        for o in P.imap_unordered(go,T,chunksize=2): R+=o
    for k in('in','out','up','fwd','down'):
        q=sorted([r for r in R if r[0]==k and r[3]>(.8 if k!='down' else .6) and r[4]>(.25 if k!='out' else .1)],key=lambda r:-r[1]);print('##',k,len(q));c={}
        for r in q:
            t=r[2].split()[0]
            if c.get(t,0)<4: c[t]=c.get(t,0)+1;print('  ',r[2])
            if sum(c.values())>26: break
