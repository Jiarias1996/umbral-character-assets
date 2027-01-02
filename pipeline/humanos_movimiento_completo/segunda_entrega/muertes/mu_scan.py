import sys,glob,os;sys.path.insert(0,'/home/claude/scripts');import numpy as np,warnings;warnings.filterwarnings('ignore')
from src import Src
out=open('/home/claude/work/V2/muertes/scan/caidas.txt','w')
for f in sorted(glob.glob('/home/claude/mocap/cmu/*.bvh')):
    try:
        S=Src(f,heading=np.array([0,-1,0.]));J=S.J
    except Exception as e: continue
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));z=J['hips'][:,2]/leg;st=max(1,round(S.fps/30));z=z[::st];c=(J['neck'][::st,2])/leg;r=S.fps/st
    n=len(z);fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),5)/leg;z=z-fl;c=c-fl;i=0;ev=[]
    while i<n-5:
        if z[i]>.8:
            w=int(2.5*r);q=np.where(z[i:i+w]<.42)[0]
            if len(q):
                k=i+q[0];s=i+np.where(z[i:k+1]>.8)[0][-1];v=np.diff(z[s:k+4]).min()*r*leg
                h=int(.4*r);ev.append((s*st,k*st,round((k-s)/r,2),round(float(v),2),round(float(c[k:k+h+1].min()),2)));i=k+int(r);continue
        i+=1
    if ev: print(os.path.basename(f)[:-4],len(J['hips']),ev[:6],file=out,flush=True)
