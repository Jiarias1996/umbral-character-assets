"""one-frame jumps on the joined clips: saltos.py NN [cmp|arm]   spike of the 2nd difference (mm) over what is around it"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from scipy.ndimage import maximum_filter1d as mf
n=sys.argv[1];k=sys.argv[2] if len(sys.argv)>2 else 'cmp';out=[]
K=['Hips','UpperChest','Head']+[s+x for s in('Left','Right') for x in('LowerArm','Hand','LowerLeg','Foot')]
for f in sorted(glob.glob(f'/home/claude/work/F/{n}/{k}/*.npz')):
    d=np.load(f);N=[str(x) for x in d['names']];H=d['H'][:,[N.index(x) for x in K]].astype(float);a=np.linalg.norm(np.diff(H,2,axis=0),axis=2)*1000;m=len(a)
    if m<20: continue
    p=np.pad(a,((9,9),(0,0)),mode='edge');env=np.maximum(mf(p,5,axis=0)[3:3+m],mf(p,5,axis=0)[15:15+m]);r=a-1.5*env;i=np.unravel_index(r.argmax(),r.shape)
    if r[i]>3.5: out.append((round(float(r[i]),1),os.path.basename(f)[:-4],K[i[1]],int(i[0])))
out.sort(reverse=True);print(n,k,len(out),out[:9],flush=True)
