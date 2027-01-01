import sys,glob,os,numpy as np
sys.path.insert(0,'/home/claude/scripts')
from bvh import BVH
CM=0.0254/0.45*1.0  # CMU units -> m  (1 unit = 1/0.45 inch)
def scan(f,scale,hip,ank,toe,sh,el,wr,ch):
    b=BVH(f,scale);P=b.p(hip);fps=b.fps;v=np.gradient(P,axis=0)*fps;k=int(fps*.5)
    vs=np.linalg.norm(np.stack([np.convolve(v[:,0],np.ones(k)/k,'same'),np.convolve(v[:,2],np.ones(k)/k,'same')]),axis=0)
    leg=b.p(hip)[:,1].max();m=slice(k,-k)
    h=b.p(hip);out=[]
    # elbow flex, arm abduction
    ua=b.p(el)-b.p(sh);fa=b.p(wr)-b.p(el);c=(ua*fa).sum(1)/np.linalg.norm(ua,axis=1)/np.linalg.norm(fa,axis=1)
    return f"{os.path.basename(f):18s} n{b.n:5d} dur{b.n/fps:6.1f}s v {np.median(vs[m]):.2f} [{np.percentile(vs[m],10):.2f},{np.percentile(vs[m],90):.2f}] hipH {leg:.2f} elbow {np.degrees(np.arccos(c))[m].min():.0f}-{np.degrees(np.arccos(c))[m].max():.0f}"
if __name__=='__main__':
    for f in sorted(glob.glob('/home/claude/mocap/100style/*.bvh')): print(scan(f,0.01,'Hips','LeftAnkle','LeftToe','LeftShoulder','LeftElbow','LeftWrist','Chest4'))
    for f in sorted(glob.glob('/home/claude/mocap/cmu/*.bvh')): print(scan(f,CM,'Hips','LeftFoot','LeftToeBase','LeftArm','LeftForeArm','LeftHand','Spine1'))
