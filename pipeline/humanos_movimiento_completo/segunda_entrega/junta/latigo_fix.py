"""spreads the whips that latigo.py finds over more frames, whole arm; two wrist flips are bridged. latigo_fix.py NN"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
n=sys.argv[1];B=body(n);N=[str(x) for x in B.N];I={x:i for i,x in enumerate(N)}
PU=[('Injured_Enter','RightHand',7,40)]*(n=='10')+[('Injured_Exit','RightHand',72,107)]*(n=='10')+[('Injured_Enter','LeftHand',18,46)]*(n=='13')+[('Scared_Walk_Start','LeftHand',100,148)]*(n in('03','05','09','12'))
def load(f): d=dict(np.load(f));G=d['G'].astype(float);return d,Ro.from_matrix(G.reshape(-1,3,3)).as_matrix().reshape(G.shape),d['H'].astype(float)
def save(f,d,G,H): d['G'],d['H']=G.astype(np.float32),H;os.remove(f);np.savez(f,**d)
def puente(G,H,b,a,z):
    L=loc(B,G);O=off(B,G,H);i=I[b];D=Ro.from_matrix(L[a,i].T@L[z,i]).as_rotvec();u=np.arange(z-a+1)/(z-a);w=u*u*(3-2*u);L[a:z+1,i]=L[a,i]@Ro.from_rotvec(D[None]*w[:,None]).as_matrix();return glo(B,L,O,H[:,0]),round(float(np.degrees(np.linalg.norm(D))))
def step(G,b): i=I[b];p=B.par[i];L=tr(G[:,p])@G[:,i];D=tr(L[:-1])@L[1:];return np.degrees(np.arccos(np.clip((np.trace(D,axis1=1,axis2=2)-1)/2,-1,1)))
R=[];DIR=f'/home/claude/work/F/{n}/cmp/'
for c,b,a,z in PU:
    d,G,H=load(DIR+c+'.npz');(G,H),an=puente(G,H,b,a,z);save(DIR+c+'.npz',d,G,H);R.append((c,b,'puente',an))
for f in sorted(glob.glob(DIR+'*.npz')):
    c=os.path.basename(f)[:-4]
    if c.startswith(('Punch','Kick','Knee','Knife','Death','Knock','Hit','Stagger','Fight')): continue
    d0=np.load(f);m=len(d0['H'])
    if m<60: continue
    G0=d0['G'].astype(float);loop=c in('Scared_Run','Scared_Walk');todo=[]
    for s in('Left','Right'):
        for b in('UpperArm','LowerArm','Hand'):
            a=step(G0,s+b)
            if a.max()>9 and a.max()>3*np.percentile(a[max(0,a.argmax()-30):a.argmax()+31],70): todo.append(s);break
    for s in todo:
        d,G,H=load(f);bones=[x for x in N if x in[s+q for q in('UpperArm','LowerArm','Hand','ElbowHelper','LowerArmTwist')]];v0=max(step(G,s+b).max() for b in('UpperArm','LowerArm','Hand'));H0=H.copy()
        for it in range(6):
            a=np.max([step(G,s+b) for b in('UpperArm','LowerArm','Hand')],0);i=int(a.argmax())
            if a[i]<8: break
            sg=5.+2*it;w=int(3.2*sg);z0,z1=max(0,i-w),min(m-1,i+w);
            if loop and (z0==0 or z1==m-1): break
            G,H=suaviza(B,G,H,bones,z0,z1,sg)
        v1=max(step(G,s+b).max() for b in('UpperArm','LowerArm','Hand'));save(f,d,G,H);R.append((c,s,i,round(float(v0),1),round(float(v1),1),'mm',round(float(np.linalg.norm(H-H0,axis=2).max()*1000))))
print(n,R,flush=True)
