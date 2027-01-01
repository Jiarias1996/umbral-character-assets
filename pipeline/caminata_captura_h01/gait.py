import numpy as np,sys,glob
sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import find_peaks,savgol_filter
def metrics(J,fps,label=''):
    fwd=np.array([0,-1,0.]);r={};leg=np.median(J['hips'][:,2])
    ev={}
    for s in 'LR':   # heel strike: max forward excursion of ankle relative to hips (Zeni)
        x=((J[s+'ft']-J['hips'])@fwd);hs,_=find_peaks(x,distance=int(.6*fps),prominence=.15);to,_=find_peaks(-x,distance=int(.6*fps),prominence=.15);ev[s]=(hs,to)
        kn=ang(J[s+'th']-J[s+'sh'],J[s+'sh']-J[s+'ft'])*0+ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh']);r[s+'knee']=(kn.min(),kn.max())
        ua=J[s+'fa']-J[s+'ua'];sw=np.degrees(np.arctan2(ua@fwd,-ua[:,2]));sg=1 if s=='L' else -1;ab=np.degrees(np.arctan2(sg*ua[:,0],-ua[:,2]))
        r[s+'shoulder']=(sw.min(),sw.max());r[s+'abd']=(ab.min(),ab.max());el=ang(ua,J[s+'hand']-J[s+'fa']);r[s+'elbow']=(el.min(),el.max())
        t=J[s+'toe'];v=np.linalg.norm(np.gradient(t,axis=0)[:,:2],axis=1)*fps;low=t[:,2]<np.percentile(t[:,2],20);r[s+'skate']=(np.median(v[low]),np.percentile(v[low],80))
    p=J['Lth']-J['Rth'];yaw=np.degrees(np.arctan2(-p[:,1],p[:,0]));obl=np.degrees(np.arcsin(p[:,2]/np.linalg.norm(p,axis=1)))
    c=J['Lua']-J['Rua'];cy=np.degrees(np.arctan2(-c[:,1],c[:,0]));r['pelvYaw']=np.ptp(yaw);r['pelvObl']=np.ptp(obl);r['thorYaw']=np.ptp(cy);r['corr']=np.corrcoef(yaw-savgol_filter(yaw,len(yaw)//2*2-1,1),cy-savgol_filter(cy,len(cy)//2*2-1,1))[0,1]
    h=J['hips'];r['bob']=np.ptp(h[:,2]-np.poly1d(np.polyfit(np.arange(len(h)),h[:,2],1))(np.arange(len(h))));r['sway']=np.ptp(h[:,0]-np.poly1d(np.polyfit(np.arange(len(h)),h[:,0],1))(np.arange(len(h))))
    r['width']=abs(np.median([J['Lft'][i,0] for i in ev['L'][0]] or [0])-np.median([J['Rft'][i,0] for i in ev['R'][0]] or [0]))
    r['v']=(h[0,1]-h[-1,1])/(len(h)-1)*fps
    al=np.sort(np.r_[ev['L'][0],ev['R'][0]]);r['cad']=60*fps/np.mean(np.diff(al)) if len(al)>1 else 0
    jk=max(np.percentile(np.linalg.norm(np.diff(J[k],3,axis=0),axis=1)*fps**3,95) for k in('Lhand','Rhand','head'));r['jerk']=jk
    return r,ev
if __name__=='__main__':
    def f(x): return '-'.join(f'{a:.2f}' if abs(a)<1 else f'{a:.0f}' for a in x) if isinstance(x,tuple) else f'{x:.2f}'
    for i in sys.argv[1:]:
        S=Src(f'/home/claude/mocap/cmu/{i}.bvh');r,ev=metrics(S.J,S.fps);print(i,S.n,' '.join(f'{k}={f(v)}' for k,v in r.items()),'HS',ev['L'][0],ev['R'][0])
