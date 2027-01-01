"""turning takes: heading (pelvis) and travel direction over time, feet on the floor. turnscan.py out.png take ..."""
import sys,subprocess,os;sys.path.insert(0,'/home/claude/scripts')
from src import *;from scipy.signal import butter,filtfilt
from scipy.ndimage import gaussian_filter1d as gf
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P={os.path.basename(p)[:-4]:p for p in open('/tmp/ls.txt').read().split('\n') if p.endswith('.bvh')};Q=sys.argv[2:];F,ax=plt.subplots(len(Q),1,figsize=(20,2.5*len(Q)))
for a,q in zip(np.atleast_1d(ax),Q):
    f='/home/claude/mocap/cmu/'+q+'.bvh'
    if not os.path.exists(f): open(f,'wb').write(subprocess.run(['git','-C','/home/claude/una-dinosauria/cmu-mocap','show','HEAD:'+P[q]],capture_output=True).stdout)
    S=Src(f,heading=np.array([0,-1,0.]));J=S.J;h=filtfilt(*butter(3,4/60),J['hips'],axis=0);V=np.gradient(h,axis=0)*120;v=np.linalg.norm(V[:,:2],axis=1);lt=gf(J['Lth']-J['Rth'],6,axis=0);y=np.degrees(np.unwrap(np.arctan2(lt[:,1],lt[:,0])));y-=np.median(y[:20]);t=np.arange(S.n);a.plot(t,v*60,'k',lw=1);a.plot(t,y,'g')
    hd=gf((R_:=S.R['head'])[:,:,1],6,axis=0);o='';
    for s,c in(('L','tab:orange'),('R','tab:blue')):
        vv=np.linalg.norm(np.gradient(J[s+'toe'],axis=0),axis=1)*120;va=np.linalg.norm(np.gradient(J[s+'ft'],axis=0),axis=1)*120;z=J[s+'toe'][:,2];on=(gf(vv,2)<.35)&(z<np.percentile(z,5)+.05);a.fill_between(t,-30 if s=='L' else -60,0 if s=='L' else -30,where=on,color=c)
        rel=ang(J[s+'sh']-J[s+'ft'],J[s+'toe']-J[s+'ft']);bad=np.where(np.abs(np.gradient(rel))>7)[0];o+=f' {s} raros {len(bad)}'
    a.set_title(f'{q} n{S.n} giro {y[-10:].mean():.0f}° (v negro x60, g rumbo){o}',fontsize=9);a.grid(alpha=.4);a.set_xlim(0,S.n);a.xaxis.set_major_locator(plt.MaxNLocator(40))
plt.tight_layout();plt.savefig(sys.argv[1],dpi=55)
