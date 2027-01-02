"""whips: a limb bone that turns much faster than around it, in a few frames (bad elbow, wrist flip). latigo.py NN"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
n=sys.argv[1];B=body(n);N=[str(x) for x in B.N];I={x:i for i,x in enumerate(N)};BO=[s+x for s in('Left','Right') for x in('UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot')]+['Head','UpperChest','Hips'];ix=[I[b] for b in BO];pa=[B.par[i] for i in ix]
R=[]
def scan(G):
    L=tr(G[:,pa])@G[:,ix];D=tr(L[:-1])@L[1:];a=np.degrees(np.arccos(np.clip((np.trace(D,axis1=2,axis2=3)-1)/2,-1,1)));return a
for f in sorted(glob.glob(f'/home/claude/work/F/{n}/cmp/*.npz')+([] if len(sys.argv)>2 else glob.glob(f'/home/claude/work/F/{n}/arm/*.npz'))):
    c=os.path.basename(f)[:-4];d=np.load(f);G=d['G'].astype(float)
    if len(G)<30: continue
    a=scan(G);lim=20. if c.startswith(('Punch','Kick','Knee','Knife','Death','Knock','Hit','Stagger','Fight')) else 9.
    for j in range(a.shape[1]):
        i=int(a[:,j].argmax());v=a[i,j]
        if v<lim: continue
        w=a[max(0,i-30):i+31,j];wd=int((w>v/2).sum());r=v/max(np.percentile(w,70),.3)
        if r>3: R.append((round(float(v),1),c,BO[j],i,wd,round(float(r),1)))
R.sort(reverse=True);print(n,len(R),R[:24],flush=True)
