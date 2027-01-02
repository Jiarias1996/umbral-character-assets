"""best loops inside a take: same pose and speed at both ends, little change of heading. tr_loops.py take minL maxL [f0 f1] (seconds)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from hr_gait import path
from scipy.ndimage import gaussian_filter1d as gf
i,lo,hi=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);S=Src(path(i),heading=np.array([0,-1,0.]));fp=S.fps;K=['hips','neck','head','headend']+[s+k for s in'LR' for k in('ua','fa','hand','sh','ft','toe')]
X=np.stack([gf(S.J[k],fp/60*2,axis=0) for k in K],1);lt=gf(S.J['Lth']-S.J['Rth'],fp/6,axis=0);a=np.unwrap(np.arctan2(lt[:,1],lt[:,0]));c,s=np.cos(-a),np.sin(-a);R=np.zeros((S.n,3,3));R[:,0,0]=c;R[:,0,1]=-s;R[:,1,0]=s;R[:,1,1]=c;R[:,2,2]=1
o=X[:,0]*[1,1,0];P=np.einsum('nij,nkj->nki',R,X-o[:,None]);V=np.einsum('nij,nkj->nki',R,np.gradient(X,axis=0)*fp);q=max(1,int(fp//30));f0=int(float(sys.argv[4])*fp) if len(sys.argv)>4 else 3;f1=int(float(sys.argv[5])*fp) if len(sys.argv)>5 else S.n-3
import os;MV=float(os.environ.get('MV','0'))
hp=gf(X[:,0],fp/4,axis=0);res=[]
for L in range(int(lo*fp),min(int(hi*fp),f1-f0),q):
    f=np.arange(f0,f1-L,q)
    if not len(f): continue
    d=np.linalg.norm(P[f]-P[f+L],axis=2);dv=np.linalg.norm(V[f]-V[f+L],axis=2);da=np.degrees(np.abs(a[f]-a[f+L]));cost=d.mean(1)*100+dv.mean(1)*8+da*.12
    for j in np.argsort(cost)[:60]: res.append((cost[j],f[j],L,d[j].max()*100,da[j]))
res.sort();used=[]
for c_,f,L,dm,da in res:
    w=slice(f,f+L);h=hp[f+L]-hp[f]
    if np.linalg.norm(h[:2])*fp/L<MV: continue
    fw=np.array([np.sin(a[f:f+L].mean()),-np.cos(a[f:f+L].mean())]);
    if (h[:2]@fw)/np.linalg.norm(h[:2])<.9: continue
    if any(abs(f-u)<fp*.25 and abs(L-l)<fp*.25 for u,l in used): continue
    used.append((f,L));w=slice(f,f+L);h=hp[f+L]-hp[f];y=np.degrees(a[w]-a[f]);hd=S.R['head'][w];g=(hd@np.array([0,0,1.]))
    print(f'{i} f{f} L{L} {L/fp:.2f}s costo {c_:.1f} peor {dm:.0f}cm rumbo {da:.0f} (rango {np.ptp(y):.0f}) avance {np.linalg.norm(h[:2]):.2f} m {np.linalg.norm(h[:2])*fp/L:.2f} m/s')
    if len(used)>=8: break
