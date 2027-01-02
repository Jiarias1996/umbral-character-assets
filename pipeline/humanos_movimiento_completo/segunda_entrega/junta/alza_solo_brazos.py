import sys;sys.path.insert(0,'/home/claude/scripts')
"""hands, forearms and feet that go through the floor are lifted: the arm turns at the shoulder, the foot at the ankle, the shin at the knee.  alza.py NN"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
from scipy.ndimage import maximum_filter1d as mf
n=sys.argv[1];B=body(n);N_=[str(x) for x in B.N];I={x:i for i,x in enumerate(N_)};dom=B.PW.argmax(1);rg=np.random.default_rng(3)
def pick(p,k): q=np.where(np.isin(dom,[I[x] for x in N_ if p(x)]))[0];return rg.choice(q,min(k,len(q)),replace=False)
FG=('Thumb','Index','Middle','Ring','Little')
LIMB={}
for s in('Left','Right'):
    LIMB[s+'Arm']=(pick(lambda x:x.startswith(s) and any(a in x for a in FG+('Hand','LowerArm','Elbow')),420),s+'UpperArm',s+'Hand')
    if 0: LIMB[s+'Foot']=(pick(lambda x:x in(s+'Foot',s+'Toes'),420),s+'Foot',s+'Toes')
    if 0: LIMB[s+'Shin']=(pick(lambda x:x in(s+'LowerLeg',s+'KneeHelper'),260),s+'UpperLeg',s+'LowerLeg')
AL=rg.choice(len(B.P),1200,replace=False)
def z_(G,H,ix):
    z=0;P,W=B.P[ix],B.PW[ix]
    for i in range(len(B.N)):
        w=W[:,i]
        if w.max()>1e-3: z=z+(np.einsum('nb,vb->nv',(G[:,i]@B.RR[i].T)[:,2],P-B.RH[i])+H[:,i,2][:,None])*w
    return z
KID={b:[x for x in N_] for b in()}
def kids(i):
    o=[i]
    for j,p in enumerate(B.par):
        if p in o and j not in o: o.append(j)
    return o
R=[]
for f in sorted(glob.glob(f'/home/claude/work/F/{n}/cmp/Cower_Enter.npz')):
    c=os.path.basename(f)[:-4];d=np.load(f);G=d['G'].astype(float);H=d['H'].astype(float);m=len(H)
    if m<30 or z_(G[::4],H[::4],AL).min()>-.012: continue
    a0=z_(G[::2],H[::2],AL).min();t=np.arange(m);done=[]
    for k,(ix,piv,tip) in LIMB.items():
        for it in range(4):
            q=np.interp(t,t[::2],z_(G[::2],H[::2],ix).min(1));dz=np.maximum(-q-.004,0)
            if dz.max()<.004: break
            dz=gf(mf(dz,41),13.,mode='nearest');e=np.minimum(np.minimum(t,m-1-t)/10.,1);dz=dz*e*e*(3-2*e);p,w=I[piv],I[tip];v=H[:,w]-H[:,p];h=np.linalg.norm(v[:,:2],axis=1);L=np.linalg.norm(v,axis=1);ang=np.degrees(dz/np.maximum(h,.35*L));ang=np.minimum(ang,40.)
            ax_=np.stack([v[:,1],-v[:,0],0*h],1)/np.maximum(h,1e-4)[:,None];Q=rv(gf(ax_*ang[:,None],9.,axis=0,mode='nearest')*e[:,None]);ks=kids(p)
            if k.endswith('Shin'): pass
            pv=H[:,p].copy()
            for i in ks: G[:,i]=Q@G[:,i];H[:,i]=pv+np.einsum('nij,nj->ni',Q,H[:,i]-pv)
            done.append(k+str(round(float(ang.max()))))
    a1=z_(G[::2],H[::2],AL).min()
    if done: e=dict(d);e['G'],e['H']=G.astype(np.float32),H;os.remove(f);np.savez(f,**e)
    R.append((c,round(a0*1000),round(a1*1000),done))
print(n,R,flush=True)
