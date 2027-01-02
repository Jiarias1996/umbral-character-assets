"""jumps of one frame: for each clip and joint, worst third difference of its position against the same joint of humano 01. h_acel.py NN [cmp|arm] [regex]"""
import sys,os,glob,re,numpy as np
n,kd=sys.argv[1:3];rx=sys.argv[3] if len(sys.argv)>3 else '.';r=[]
def q(H): return np.linalg.norm(np.diff(H,2,axis=0),axis=2)*14400 if len(H)>3 else np.zeros((1,H.shape[1]))
for f in sorted(glob.glob(f'/home/claude/work/V2/armas/H/{n}/{kd}/*.npz')):
    c=os.path.basename(f)[:-4]
    if not re.match(rx,c) or 'Injured' in c: continue
    s=[x for x in(f'/home/claude/work/M/cmp/{c}.npz',f'/home/claude/work/PK/{c}.npz',f'/home/claude/work/N/arm/{c}.npz') if os.path.exists(x)][0];a,b=np.load(s),np.load(f);N=[str(x) for x in b['names']];H,K=a['H'],b['H'];H=H-H[:,1:2];K=K-K[:,1:2];x,y=q(H),q(K)
    from scipy.ndimage import maximum_filter1d as mf
    e=y-1.6*mf(x,9,axis=0)-15
    for j,k in enumerate(N):
        if k in('LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot','Head','UpperChest','LeftUpperArm','RightUpperArm') and e[:,j].max()>0: i=int(e[:,j].argmax());r.append((round(float(e[i,j])),c,k,i,round(float(y[i,j])),round(float(x[i,j])),int((e[:,j]>0).sum())))
r.sort(reverse=True);cl={x[1] for x in r if x[0]>40};print(n,kd,len(glob.glob(f'/home/claude/work/V2/armas/H/{n}/{kd}/*.npz')),'clips con salto >40:',len(cl),'|',' '.join(f'{c}.{k}@{i}:{y}/{x}x{m}' for _,c,k,i,y,x,m in r[:9]))
