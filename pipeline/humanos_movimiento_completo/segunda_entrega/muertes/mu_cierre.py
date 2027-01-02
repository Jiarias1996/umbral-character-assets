"""MUN=NN mu_cierre.py : last pass over every delivered clip: both ends bone by bone equal to what they join (Idle, or his own Down), difference faded in 12 frames"""
from mu_final import *
import glob
O=f'/home/claude/work/V2/muertes/H/{MUN}/cmp/';IDb=clip('Idle');idl=(IDb[0][0],IDb[1][0]-IDb[1][0,0]);C={}
def ref(c): d=np.load(O+c+'.npz');return d['G'][0].astype(float),d['H'][0]-d['H'][0,0]
for f in sorted(glob.glob(O+'*.npz')):
    c=os.path.basename(f)[:-4];a=b=None
    if c.startswith(('Death','Hit','Stagger','Knockdown')): a=idl
    if c.startswith(('Hit','Stagger','GetUp')): b=idl
    if c.startswith('GetUp'): a=ref(c.replace('GetUp','Down')+'_Idle')
    if c.startswith('Knockdown'): b=ref(c.replace('Knockdown','Down')+'_Idle')
    if a is None and b is None: continue
    d=np.load(f);D={k:d[k] for k in d.files};G=D['G'].astype(float);H=D['H'];n=len(G);L=LOC(G);root=H[:,0].copy();P=H[:,1].copy()
    for r,w,i in((a,smooth5(1-np.arange(n)/12),0),(b,smooth5(1-(n-1-np.arange(n))/12),n-1)):
        if r is None: continue
        dv=Ro.from_matrix(tr(L[i])@LOC(r[0][None])[0]).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*dv[None]).reshape(-1,3)).as_matrix().reshape(L.shape);P=P+w[:,None]*(r[1][1]-(P[i]-root[i]))
    G=GLO(L);h=FK(G,P,root);D['G']=G.astype(np.float32);D['H']=h;np.savez(f,**D)
print(MUN,'cerrados',end=' ',flush=True)
