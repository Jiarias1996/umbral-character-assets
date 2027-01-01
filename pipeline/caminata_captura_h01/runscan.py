import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import level
from scipy.signal import butter,filtfilt,find_peaks
K=['hips','sp1','sp2','sp3','neck','neck1','head']+[s+k for s in'LR' for k in('ua','fa','th','sh','ft','toe')]
def rotd(a,b): return np.degrees(np.arccos(np.clip((np.einsum('...ji,...jk->...ik',a,b).trace(axis1=-2,axis2=-1)-1)/2,-1,1)))
fw=np.array([0,-1,0.])
for i in sys.argv[1:]:
    try:S=Src(f'/home/claude/mocap/cmu/{i}.bvh')
    except Exception as e: print(i,'ERR',e);continue
    J=S.J;b,a=butter(3,10/60);h=J['hips'];v=np.linalg.norm(np.gradient(filtfilt(b,a,h,axis=0),axis=0)[:,:2],axis=1)*120
    ns={k:round(float(np.sqrt(np.mean((J[k]-filtfilt(b,a,J[k],axis=0))[5:-5]**2))*1000),1) for k in('Lhand','Rhand','Lft','Rft')}
    best=(9e9,)
    for L in range(72,110):
        for f in range(3,S.n-L-3,2):
            if v[f:f+L].min()<1.8 or np.ptp(v[f:f+L])>.9: continue
            d=np.array([rotd(S.R[k][f],S.R[k][f+L]) for k in K]);z=abs(h[f,2]-h[f+L,2])*50;c=d.mean()+z
            if c<best[0]: best=(c,f,L,d.mean(),d.max(),K[d.argmax()])
    if best[0]>1e8: print(i,S.n,'sin ciclo estable v',v.min().round(1),v.max().round(1));continue
    _,f,L,dm,dx,kk=best;q=slice(f,f+L);o=f"{i} n{S.n} f{f} L{L} v{v[q].mean():.2f} cierre {dm:.1f}/{dx:.0f}{kk} ruido{list(ns.values())} "
    th=S.R['sp3'];
    for s in'LR':
        sg=1 if s=='L' else -1;ua=np.einsum('nji,nj->ni',th,J[s+'fa']-J[s+'ua'])[q];fa=(J[s+'hand']-J[s+'fa'])[q];el=ang((J[s+'fa']-J[s+'ua'])[q],fa);sw=np.degrees(np.arctan2(ua@fw,-ua[:,2]));ab=np.degrees(np.arctan2(sg*ua[:,0],np.hypot(ua[:,1],ua[:,2])));inc=np.degrees(np.arcsin(unit(fa)[:,2]))
        kn=ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh'])[q];hl=np.einsum('nji,nj->ni',th,J[s+'hand']-J['sp3'])[q,0]*sg
        o+=f"| {s} hombro {sw.min():.0f}/{sw.max():.0f} abd {ab.min():.0f}/{ab.max():.0f} codo {el.min():.0f}/{el.max():.0f} anteb {inc.min():.0f}/{inc.max():.0f} manoX {hl.min()*100:.0f}/{hl.max()*100:.0f} rod {kn.min():.0f}/{kn.max():.0f} "
    o+=f"| bob {np.ptp(h[q,2])*100:.0f}cm lean {np.degrees(np.arctan2(((J['neck']-J['hips'])@fw)[q].mean(),(J['neck']-J['hips'])[q,2].mean())):.0f}"
    print(o)
