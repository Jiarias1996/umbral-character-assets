"""asymmetry of support and speed of a take, per straight stretch.  hr_gait.py take[:f0:f1] ..."""
import sys,os;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.ndimage import gaussian_filter1d as gf
def path(i):
    for p in('/home/claude/mocap/cmu/','/home/claude/work/V2/heridos/100style/','/home/claude/mocap/100style/'):
        if os.path.exists(p+i+'.bvh'): return p+i+'.bvh'
def stance(S):
    fp=S.fps;o={}
    for s in'LR':
        t=S.J[s+'toe'];a=S.J[s+'ft'];v=np.minimum(np.linalg.norm(gf(np.gradient(t,axis=0),fp/60,axis=0),axis=1),np.linalg.norm(gf(np.gradient(a,axis=0),fp/60,axis=0),axis=1))*fp;o[s]=gf((v<.22).astype(float),fp/40)>.5
    return o
def runs(m,mn=1):
    e=np.diff(np.r_[0,m.astype(int),0]);return [(a,b) for a,b in zip(np.where(e==1)[0],np.where(e==-1)[0]) if b-a>=mn]
if __name__=='__main__':
    for j in sys.argv[1:]:
        i,*q=j.split(':');S=Src(path(i),heading=np.array([0,-1,0.]));fp=S.fps;a,b=(int(x) for x in q) if q else (0,S.n);st=stance(S);J=S.J;sl=slice(a,b)
        leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));hp=gf(J['hips'],fp*.4,axis=0);sp=np.linalg.norm(np.gradient(hp,axis=0)[:,:2],axis=1)*fp;mv=sp>.25*np.percentile(sp[sl],80);mv&=(np.arange(S.n)>=a)&(np.arange(S.n)<b)
        d={s:[(y-x)/fp for x,y in runs(st[s],int(.06*fp)) if mv[x] and mv[min(y,S.n-1)] and y-x<2.5*fp] for s in'LR'};sw={s:[(y-x)/fp for x,y in runs(~st[s],int(.06*fp)) if mv[x] and mv[min(y,S.n-1)] and y-x<2.5*fp] for s in'LR'}
        kn={s:ang(J[s+'sh']-J[s+'th'],J[s+'ft']-J[s+'sh']) for s in'LR'};md=lambda x:round(float(np.median(x)),2) if len(x) else 0
        lt=gf(J['Lth']-J['Rth'],fp/3,axis=0);f=unit(np.c_[lt[:,1],-lt[:,0],lt[:,0]*0]);up=J['neck']-J['hips'];ln=np.degrees(np.arctan2((up*f).sum(1),up[:,2]));side=np.degrees(np.arctan2((up*unit(lt*[1,1,0])).sum(1),up[:,2]))
        singL=(st['L']&~st['R']&mv).sum();singR=(st['R']&~st['L']&mv).sum()
        print(f"{i:16s} {S.n/fp:5.1f}s vel {np.median(sp[mv]):.2f} m/s ({np.median(sp[mv])/leg:.2f} L/s) | apoyo solo I/D {singL/max(mv.sum(),1):.2f}/{singR/max(mv.sum(),1):.2f} | vuelo I/D {md(sw['L'])}/{md(sw['R'])} s | rodilla vuelo I/D {np.percentile(kn['L'][mv],95):.0f}/{np.percentile(kn['R'][mv],95):.0f} media {kn['L'][mv].mean():.0f}/{kn['R'][mv].mean():.0f} | tronco adel {np.median(ln[mv]):.0f} ({np.ptp(np.percentile(ln[mv],[10,90])):.0f}) lado(+izq) {np.median(side[mv]):.0f} ({np.ptp(np.percentile(side[mv],[10,90])):.0f})")
