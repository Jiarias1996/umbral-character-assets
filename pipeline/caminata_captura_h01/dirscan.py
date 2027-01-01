import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
from multiprocessing import Pool
K=['hips','sp1','sp2','sp3','neck1','head']+[s+k for s in'LR' for k in('ua','fa','th','sh','ft')]
def work(i):
    try:S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]))
    except Exception as e: return f'{i} ERR {e}'
    J=S.J;b,a=butter(3,8/60);h=filtfilt(b,a,J['hips'],axis=0);lat=J['Lth']-J['Rth'];yaw=np.unwrap(np.arctan2(lat[:,1],lat[:,0]));yaw=filtfilt(b,a,yaw)
    v=np.gradient(h,axis=0)*120;vl=v[:,0]*np.cos(yaw)+v[:,1]*np.sin(yaw);vf=v[:,0]*np.sin(yaw)-v[:,1]*np.cos(yaw)
    ns=max(float(np.sqrt(np.mean((J[k]-filtfilt(b,a,J[k],axis=0))[5:-5]**2))*1000) for k in('Lhand','Rhand','Lft','Rft'))
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1))
    V=np.stack([np.stack([np.cos(-yaw),-np.sin(-yaw),0*yaw],1),np.stack([np.sin(-yaw),np.cos(-yaw),0*yaw],1),np.stack([0*yaw,0*yaw,1+0*yaw],1)],1)
    # features: joint offsets from hips in facing frame (metres)
    Fx=np.stack([np.einsum('nij,nj->ni',V,J[k]-J['hips']) for k in('head','Lhand','Rhand','Lfa','Rfa','Lsh','Rsh','Lft','Rft','neck')],1)
    res=[]
    for L in range(70,260,2):
        m=np.arange(2,S.n-L-2,4)
        if not len(m): continue
        d=np.linalg.norm(Fx[m]-Fx[m+L],axis=2);c=d.mean(1)*100+np.abs(yaw[m]-yaw[m+L])*6
        for j in np.argsort(c)[:3]:
            f=m[j];q=slice(f,f+L);VL,VF=vl[q].mean(),vf[q].mean()
            if np.hypot(VL,VF)<.2: continue
            # both feet must step
            amp=min(np.ptp(Fx[q,7,:2],axis=0).max(),np.ptp(Fx[q,8,:2],axis=0).max())
            if amp<.12: continue
            res.append((c[j],d[j].max()*100,f,L,VL,VF))
    res.sort();o=f'{i} n{S.n} ruido{ns:.1f}';used=[]
    for r in res:
        if any(abs(r[2]-u)<50 for u in used): continue
        used.append(r[2]);f,L=r[2],r[3];q=slice(f,f+L);kn=[ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh'])[q] for s in'LR'];lean=np.degrees(np.arctan2(-Fx[q,9,1].mean(),Fx[q,9,2].mean()));el=[ang((J[s+'fa']-J[s+'ua'])[q],(J[s+'hand']-J[s+'fa'])[q]).mean() for s in'LR']
        o+=f"\n    f{f} L{L} cierre {r[0]:.1f}cm max{r[1]:.0f} vlat {r[4]:+.2f} vfr {r[5]:+.2f} cadera {(J['hips'][q,2].mean()-min(J['Lft'][q,2].min(),J['Rft'][q,2].min()))/leg:.2f} rod {kn[0].min():.0f}-{kn[0].max():.0f}/{kn[1].min():.0f}-{kn[1].max():.0f} incl {lean:.0f} codos {el[0]:.0f}/{el[1]:.0f}"
        if len(used)>3: break
    return o
with Pool(4) as p:
    for o in p.imap(work,sys.argv[1:]): print(o,flush=True)
