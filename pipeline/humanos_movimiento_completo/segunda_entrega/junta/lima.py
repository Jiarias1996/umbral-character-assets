"""takes the one-frame jumps out of the joined unarmed clips, limb by limb, ends untouched: lima.py NN"""
import sys,glob,os,json;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
from scipy.ndimage import maximum_filter1d as mf
n=sys.argv[1];O=f'/home/claude/work/F/{n}/cmp/';B=body(n);N_=[str(x) for x in B.N];K=['Hips','UpperChest','Head']+[s+x for s in('Left','Right') for x in('LowerArm','Hand','LowerLeg','Foot')];ix=[N_.index(x) for x in K]
ev=json.load(open('/mnt/project-files/umbral-piloto/combate_y_capsula/eventos.json'));HIT={c:[int(x['cuadro']) for x in v.get('contactos',[])] for g in('punos_y_patadas','cuchillo') for c,v in ev[g].items() if isinstance(v,dict)}
def spikes(H):
    a=np.linalg.norm(np.diff(H[:,ix],2,axis=0),axis=2)*1000;m=len(a);p=np.pad(a,((9,9),(0,0)),mode='edge');return a-1.5*np.maximum(mf(p,5,axis=0)[3:3+m],mf(p,5,axis=0)[15:15+m])
R=[];W=[];SX=np.random.default_rng(3).choice(len(B.P),1500,replace=False);PP,WW=B.P[SX],B.PW[SX];NR=0
def lowz(G,H,a,b):
    G,H=G[a:b:3],H[a:b:3];z=0
    for i in range(len(B.N)):
        w=WW[:,i]
        if w.max()>1e-3: z=z+(np.einsum('nb,vb->nv',(G[:,i]@B.RR[i].T)[:,2],PP-B.RH[i])+H[:,i,2][:,None])*w
    return z.min(1)
for f in sorted(glob.glob(O+'*.npz')):
    c=os.path.basename(f)[:-4];d=np.load(f);H=d['H'].astype(float);m=len(H)
    if m<40 or c.startswith(('Fight','Punch','Kick','Knee','Knife')): continue
    G=None;tried={};fall=c.startswith(('Death','Knockdown'));cut=c.endswith('_Impact') or c in HIT and c.startswith('Knife')
    for it in range(14):
        r=spikes(H);s=r.copy()
        for (i,j),v in tried.items():
            if v>=3: s[max(0,i-4):i+5,j]=0
        if cut:
            for h in HIT.get(c,[]): s[max(0,h-7):h+5]=0
        if fall: s[:,:3]-=12;s[:,[4,8]]-=3
        s[:5]=0;s[-5:]=0;i,j=np.unravel_index(s.argmax(),s.shape)
        if s[i,j]<5: break
        if G is None: G=d['G'].astype(float);G=Ro.from_matrix(G.reshape(-1,3,3)).as_matrix().reshape(G.shape);H0=H
        b=K[j];S='Left' if b.startswith('Left') else 'Right';bones=['Neck','Head'] if b=='Head' else ['Spine','Chest','UpperChest'] if b in('Hips','UpperChest') else [S+x for x in('Shoulder','UpperArm','LowerArm','Hand','ElbowHelper','LowerArmTwist')] if 'Arm' in b or 'Hand' in b else [S+x for x in('UpperLeg','LowerLeg','Foot','KneeHelper','Toes')]
        k=(i,j);near=[q for q in tried if abs(q[0]-i)<5 and q[1]==j];k=near[0] if near else k;tried[k]=tried.get(k,0)+1;sg=2.2+1.1*tried[k] if 'Leg' in b or 'Foot' in b else 3.+1.5*tried[k];w=int(4*sg)
        R.append((round(float(r[i,j]),1),c,b,int(i)));A,Z=max(0,i+1-w),min(m-1,i+1+w);G2,H2=suaviza(B,G,H,[x for x in bones if x in N_],A,Z,sg);dz=np.minimum(lowz(G2,H2,A,Z),0)-np.minimum(lowz(G,H,A,Z),0)
        if dz.min()<-.004: tried[k]=3;NR+=1;R.pop();continue
        G,H=G2,H2
    if G is not None:
        e=dict(d);e['G'],e['H']=G.astype(np.float32),H;os.remove(f);np.savez(f,**e);mv=np.linalg.norm(H-H0,axis=2).max()*1000;W.append((round(float(mv)),c))
W.sort(reverse=True);print(n,'retoques',len(R),'no por el piso',NR,'clips',len(W),'mas movidos mm',W[:7],flush=True)
