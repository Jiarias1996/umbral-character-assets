"""peaks of fist speed with the direction of the blow in the frame of the pelvis-chest: classify straight, hook, uppercut"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
from scipy.signal import find_peaks
from multiprocessing import Pool
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,18);J=S.J;out=[f'## {i}'];hl=np.median(np.linalg.norm(J['Lft']-J['Lsh'],axis=1)+np.linalg.norm(J['Lsh']-J['Lth'],axis=1))
    fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));st=J['Lft']-J['Rft']
    ev=[]
    for s in'LR':
        al=np.median(np.linalg.norm(J[s+'fa']-J[s+'ua'],axis=1)+np.linalg.norm(J[s+'hand']-J[s+'fa'],axis=1));p=J[s+'hand']-J['hips']*[1,1,0];V=np.gradient(p,axis=0)*120;v=np.linalg.norm(V,axis=1);pk,_=find_peaks(v,height=4.0,distance=14)
        for q in pk:
            l=(J['Lth']-J['Rth'])[q]*[1,1,0];l=unit(l);fw=np.array([l[1],-l[0],0]);u=V[q]/v[q];e=np.linalg.norm((J[s+'hand']-J[s+'ua']),axis=1)/al;f,la,up=u@fw,(u@l)*(1 if s=='L' else -1),u[2]
            g=np.linalg.norm(J[s+'hand']-J['head'],axis=1);hz=J[s+'hand'][q,2]-fl
            if f<.1 and la>-.5 and up<.5: continue    # retraction
            m=e[q:q+12].max();t='recto' if m>.9 and f>.7 else 'gancho' if la<-.5 else 'upper' if up>.5 else 'otro';sd=st[q]@fw
            ev.append((q,f"{q}{s}:{t} v{v[q]:.1f} f{f:.1f}l{la:.1f}u{up:.1f} e{m:.2f} z{hz/hl:.2f} pies{sd*100:.0f}"))
    return out+[x for _,x in sorted(ev)]
if __name__=='__main__':
    with Pool(4) as P:
        for o in P.imap(go,sys.argv[1:]): print(' | '.join(o))
