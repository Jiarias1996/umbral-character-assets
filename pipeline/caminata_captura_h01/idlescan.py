import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
for i in sys.argv[1:]:
    S=Src(('/home/claude/mocap/100style/' if not i[0].isdigit() else '/home/claude/mocap/cmu/')+i+'.bvh',heading=np.array([0,-1,0.]));J=S.J;fp=S.fps;b,a=butter(3,8/(fp/2));K=[k for k in J if k in('hips','head','Lhand','Rhand','Lfa','Rfa','Lsh','Rsh','Lft','Rft','neck','Lua','Rua')];F={k:filtfilt(b,a,J[k],axis=0) for k in K}
    N=S.n;best=[]
    lo,hi=int(4.5*fp),min(int(12*fp),N-20)
    X=np.stack([F[k] for k in K],1);V=np.gradient(X,axis=0)*fp
    for L in range(lo,hi,max(1,fp//12)):
        for f in range(5,N-L-5,max(1,fp//12)):
            fe=max(np.ptp(F[s+'ft'][f:f+L],axis=0).max() for s in'LR')
            if fe>.05: continue
            d=np.linalg.norm(X[f]-X[f+L],axis=1);dv=np.linalg.norm(V[f]-V[f+L],axis=1);best.append((d.mean()*100+dv.mean()*15,f,L,d.max()*100,fe*100))
    best.sort();print(i,N,fp,'sin ciclo con pies quietos' if not best else '')
    used=[]
    for c,f,L,dm,fe in best:
        if any(abs(f-u)<fp for u in used): continue
        used.append(f);q=slice(f,f+L);y=F['hips'][q];lt=(J['Lth']-J['Rth'])[q];yw=np.degrees(np.unwrap(np.arctan2(lt[:,1],lt[:,0])));hd=(F['head']-F['hips'])[q]
        print(f'  f{f} L{L} ({L/fp:.1f}s) costo {c:.1f} max {dm:.1f}cm pies {fe:.1f}cm | vaivén cadera {np.ptp(y,axis=0).round(3)*100} giro {np.ptp(yw):.0f} cabeza {np.ptp(hd,axis=0).round(3)*100} manos {[round(float(np.ptp(F[s+"hand"][q]-y,axis=0).max()*100),1) for s in "LR"]}')
        if len(used)>3: break
