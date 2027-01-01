"""backward cycles: measure every candidate take (CMU and 100STYLE). bk_scan.py"""
import sys,os,re,subprocess;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
from multiprocessing import Pool
R='/home/claude/una-dinosauria/cmu-mocap';T='/home/claude/work/BK/cmu'
def path(i):
    if i.startswith('xs:'): return f'/home/claude/mocap/100style/{i[3:]}.bvh'
    for d in('/home/claude/mocap/cmu','/home/claude/mocap/scan',T):
        if os.path.exists(f'{d}/{i}.bvh'): return f'{d}/{i}.bvh'
    P={os.path.basename(p)[:-4].lstrip('0'):p for p in open('/tmp/ls.txt').read().split('\n') if p.endswith('.bvh')}
    open(f'{T}/{i}.bvh','wb').write(subprocess.run(['git','-C',R,'show','HEAD:'+P[i.lstrip('0')]],capture_output=True).stdout);return f'{T}/{i}.bvh'
def work(i):
    try: S=Src(path(i),heading=np.array([0,-1,0.]))
    except Exception as e: return f'{i} ERR {e}'
    J=S.J;fp=S.fps;q_=int(round(fp/60));b,a=butter(3,8/(fp/2));h=filtfilt(b,a,J['hips'],axis=0);lat=J['Lth']-J['Rth'];yaw=filtfilt(b,a,np.unwrap(np.arctan2(lat[:,1],lat[:,0])))
    v=np.gradient(h,axis=0)*fp;vl=v[:,0]*np.cos(yaw)+v[:,1]*np.sin(yaw);vf=v[:,0]*np.sin(yaw)-v[:,1]*np.cos(yaw)
    ns=max(float(np.sqrt(np.mean((J[k]-filtfilt(b,a,J[k],axis=0))[5:-5]**2))*1000) for k in('Lhand','Rhand','Lft','Rft'))
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));z=0*yaw
    V=np.stack([np.stack([np.cos(yaw),np.sin(yaw),z],1),np.stack([-np.sin(yaw),np.cos(yaw),z],1),np.stack([z,z,1+z],1)],1)
    Fx=np.stack([np.einsum('nij,nj->ni',V,J[k]-J['hips']) for k in('head','Lhand','Rhand','Lfa','Rfa','Lsh','Rsh','Lft','Rft','neck')],1);res=[]
    for L in range(int(.8*fp),int(3.*fp),q_):
        m=np.arange(2,S.n-L-2,2*q_)
        if not len(m): continue
        d=np.linalg.norm(Fx[m]-Fx[m+L],axis=2);c=d.mean(1)*100+np.abs(yaw[m]-yaw[m+L])*12
        for j in np.argsort(c)[:12]:
            f=m[j];q=slice(f,f+L);VL,VF=vl[q].mean(),vf[q].mean()
            if VF>-.35 or abs(VL)>.15 or abs(yaw[f]-yaw[f+L])>.12 or np.ptp(yaw[q])>.6: continue
            if min(np.ptp(Fx[q,7,1]),np.ptp(Fx[q,8,1]))<.2: continue
            res.append((c[j],d[j].max()*100,f,L,VL,VF))
    res.sort();o=f'{i} n{S.n} fps{fp:.0f} ruido{ns:.1f}';used=[]
    for r in res:
        if any(abs(r[2]-u)<fp*.5 for u in used): continue
        used.append(r[2]);f,L=r[2],r[3];q=slice(f,f+L);kn=[ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh'])[q] for s in'LR']
        # planted foot: slide of the toe while it is the lower one
        sl=[]
        for s in'LR':
            tz=J[s+'toe'][q,2];ts=np.linalg.norm(np.gradient(J[s+'toe'],axis=0)[q,:2],axis=1)*fp;sl.append(np.sort(ts)[:int(.45*L)].mean())
        nst=sum(((Fx[f+1:f+L,7,1]-Fx[f+1:f+L,7,1].mean())>0)!=((Fx[f:f+L-1,7,1]-Fx[f+1:f+L,7,1].mean())>0))/2
        lean=np.degrees(np.arctan2(-Fx[q,9,1].mean(),Fx[q,9,2].mean()));el=[ang((J[s+'fa']-J[s+'ua'])[q],(J[s+'hand']-J[s+'fa'])[q]).mean() for s in'LR'];hy=np.degrees(np.ptp(yaw[q]))
        o+=f"\n    f{f} L{L} ({L/fp:.2f}s, {nst:.0f} zanc) cierre {r[0]:.1f}cm max{r[1]:.0f} vlat {r[4]:+.2f} vfr {r[5]:+.2f} cad {(J['hips'][q,2].mean()-min(J['Lft'][q,2].min(),J['Rft'][q,2].min()))/leg:.2f} rod {kn[0].min():.0f}-{kn[0].max():.0f}/{kn[1].min():.0f}-{kn[1].max():.0f} incl {lean:.0f} codos {el[0]:.0f}/{el[1]:.0f} pie quieto {sl[0]:.2f}/{sl[1]:.2f} vaivén {hy:.0f} sep {np.abs(Fx[q,7,0]-Fx[q,8,0]).mean()*100:.0f}cm"
        if len(used)>3: break
    return o
if __name__=='__main__':
    Q='09_12 40_02 40_03 40_04 40_05 41_02 41_03 41_04 41_05 41_06 69_34 69_35 69_36 69_37 69_38 69_39 69_40 69_41 69_50 69_51 69_52 69_53 69_54 69_55 76_01 76_02 76_09 76_11 111_01 113_01 132_13 136_25 136_26 xs:Neutral_BW xs:Swat_BW'.split()
    with Pool(2) as p:
        for o in p.imap(work,sys.argv[1:] or Q): print(o,flush=True)
