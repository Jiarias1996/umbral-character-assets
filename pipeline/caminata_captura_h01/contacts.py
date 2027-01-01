import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
def level(S,ax=1):
    """remove the floor tilt of the capture volume: fit a plane slope to the lowest toe heights along the walk"""
    pts=[]
    for s in'LR':
        t=S.J[s+'toe'];sp=np.linalg.norm(np.gradient(t,axis=0),axis=1)*S.fps
        pts+= [t[i] for i in np.where(sp<.25)[0]]
    p=np.array(pts);k=np.polyfit(p[:,ax],p[:,2],1);a=-np.arctan(k[0]);c,q=np.cos(a),np.sin(a);X=np.array([[1,0,0],[0,c,-q],[0,q,c]]) if ax==1 else np.array([[c,0,-q],[0,1,0],[q,0,c]]);o=np.array([0,0,k[1]])
    for d in S.J: S.J[d]=np.einsum('ij,nj->ni',X,S.J[d]-o)
    for d in S.R: S.R[d]=X@S.R[d]
    return np.degrees(a)
def smooth(S,hz=10):
    b,a=butter(3,hz/(S.fps/2))
    for d in S.J: S.J[d]=filtfilt(b,a,S.J[d],axis=0)
    for d in S.R:
        R=filtfilt(b,a,S.R[d],axis=0);U,_,V=np.linalg.svd(R);S.R[d]=U@V
def foot(S,s):
    R=S.R[s+'ft'];f=S.J[s+'toe']-S.J[s+'ft'];n=np.linalg.norm(f,axis=1);pit=np.degrees(np.arcsin(f[:,2]/n))
    sp=np.linalg.norm(np.gradient(S.J[s+'toe'],axis=0),axis=1)*S.fps;sa=np.linalg.norm(np.gradient(S.J[s+'ft'],axis=0),axis=1)*S.fps
    flat=(sa<.15)&(sp<.15);return pit,sp,sa,flat
if __name__=='__main__':
    for i in sys.argv[1:]:
        S=Src(f'/home/claude/mocap/cmu/{i}.bvh');a=level(S);smooth(S);print(i,'tilt',round(a,2))
        for s in'LR':
            pit,sp,sa,fl=foot(S,s);p0=np.median(pit[fl]);print(s,'flat pitch',p0.round(1),'n',fl.sum())
            for f in range(0,S.n,8): print(f"{f}:{pit[f]-p0:.0f}/{S.J[s+'toe'][f,2]*100:.1f}/{S.J[s+'ft'][f,2]*100:.1f}/{sp[f]:.1f}/{sa[f]:.1f}",end=' ')
            print()
