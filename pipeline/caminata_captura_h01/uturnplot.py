"""feet, heading and speed of captured half turns. uturnplot.py out.png take:a:b ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from scipy.ndimage import gaussian_filter1d as gf
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
Q=sys.argv[2:];nr=(len(Q)+1)//2;F,ax=plt.subplots(nr,2,figsize=(26,2.9*nr));c_={}
for a,q in zip(ax.ravel(),Q):
    k,A,B=q.split(':');A,B=int(A),int(B);S=c_.setdefault(k,None) or Src(f'/home/claude/mocap/cmu/{k}.bvh',heading=np.array([0,-1,0.]));c_[k]=S;J=S.J;h=gf(J['hips'],6,axis=0);v=np.linalg.norm(np.gradient(h[:,:2],axis=0),axis=1)*120;lt=gf(J['Lth']-J['Rth'],6,axis=0);y=np.degrees(np.unwrap(np.arctan2(lt[:,1],lt[:,0])));y-=y[A];lo,hi=max(0,A-130),min(S.n,B+130);t=np.arange(lo,hi);a.plot(t,v[t]*60,'k',lw=1);a.plot(t,y[t],'g')
    hd=gf(S.R['head'][:,:,2] if 0 else J['headend']-J['head'],6,axis=0);o=''
    for s,c in(('L','tab:orange'),('R','tab:blue')):
        vv=np.linalg.norm(np.gradient(J[s+'toe'],axis=0),axis=1)*120;va=np.linalg.norm(np.gradient(J[s+'ft'],axis=0),axis=1)*120;z=J[s+'toe'][:,2];zq=np.percentile(z,5);on=(gf(vv,2)<.35)&(z<zq+.05);off=-30 if s=='L' else -60;a.fill_between(t,off,off+30,where=on[t],color=c);fl=on&(gf(va,2)<.35);a.fill_between(t,off,off+15,where=fl[t],color='k',alpha=.35)
        rel=ang(J[s+'sh']-J[s+'ft'],J[s+'toe']-J[s+'ft']);bad=np.where(np.abs(np.gradient(rel))[lo:hi]>7)[0]+lo;kn=ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh']);kb=np.where(np.abs(np.gradient(kn))[lo:hi]>9)[0]+lo;o+=f' {s} raros pie {len(bad)}{bad[:3].tolist()} rodilla {len(kb)} ancho {z[lo:hi].min()-zq:.3f}'
        el=ang(J[s+'fa']-J[s+'ua'],J[s+'hand']-J[s+'fa'])[lo:hi];o+=f' codo {el.min():.0f}-{el.max():.0f}'
    a.axvline(A,ls=':');a.axvline(B,ls=':');a.set_title(f'{q} {y[B]:.0f}°{o}',fontsize=9);a.grid(alpha=.4);a.set_xlim(lo,hi);a.xaxis.set_major_locator(plt.MaxNLocator(30))
plt.tight_layout();plt.savefig(sys.argv[1],dpi=60)
