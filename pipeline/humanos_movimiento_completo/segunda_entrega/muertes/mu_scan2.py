import sys,glob,os;sys.path.insert(0,'/home/claude/scripts');import numpy as np,warnings;warnings.filterwarnings('ignore')
from src import Src
idx={l.split('\t')[0]:l.split('\t')[1].strip() for l in open('/home/claude/mocap/cmu_index.txt',errors='replace') if '\t' in l}
out=open('/home/claude/work/V2/muertes/scan/rodillas.txt','w')
for f in sorted(glob.glob('/home/claude/mocap/cmu/*.bvh')):
    k=os.path.basename(f)[:-4]
    try: S=Src(f,heading=np.array([0,-1,0.]));J=S.J
    except Exception: continue
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),5)
    z=lambda b:(J[b][:,2]-fl)/leg
    ks=(z('Lsh')<.17).astype(int)+(z('Rsh')<.17);up=(J['neck']-J['hips']);up=up[:,2]/np.linalg.norm(up,axis=1);h=z('hips');kn=(ks>=1)&(h>.35)&(up>.3);st=h>.85
    i=1;ev=[]
    while i<len(h):
        if kn[i] and not kn[i-1]:
            j=i
            while j<len(h) and kn[j]: j+=1
            b=np.where(st[max(0,i-240):i])[0]
            if j-i>20 and len(b): a=max(0,i-240)+b[-1];ev.append((int(a),i,j,int(ks[i:j].max()),round(float(up[i:j].mean()),2),round(float(h[i:j].mean()),2)))
            i=j
        i+=1
    if ev: print(k,idx.get(k,'?')[:50],len(h),ev[:5],file=out,flush=True)
