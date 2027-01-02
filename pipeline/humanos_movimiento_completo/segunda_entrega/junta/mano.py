"""one-frame turns of the hand or the foot that the wrist or ankle position does not show, softened at the joint: mano.py NN [medir]"""
import sys,glob,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
from scipy.ndimage import maximum_filter1d as mf
import json
n=sys.argv[1];MED=len(sys.argv)>2;B=body(n);N_=[str(x) for x in B.N];I={x:i for i,x in enumerate(N_)};P=[('LeftHand','LeftMiddleProximal'),('RightHand','RightMiddleProximal'),('LeftFoot','LeftToes'),('RightFoot','RightToes')]
ev=json.load(open('/mnt/project-files/umbral-piloto/combate_y_capsula/eventos.json'));HIT={c:[int(x['cuadro']) for x in v.get('contactos',[])] for g in('punos_y_patadas','cuchillo') for c,v in ev[g].items() if isinstance(v,dict)}
def spikes(H):
    v=np.stack([H[:,I[b]]-H[:,I[a]] for a,b in P],1);a=np.linalg.norm(np.diff(v,2,axis=0),axis=2)*1000;m=len(a);p=np.pad(a,((9,9),(0,0)),mode='edge');return a-1.5*np.maximum(mf(p,5,axis=0)[3:3+m],mf(p,5,axis=0)[15:15+m])
R=[];NB=0
for f in sorted(glob.glob(f'/home/claude/work/F/{n}/cmp/*.npz')+glob.glob(f'/home/claude/work/F/{n}/arm/*.npz')):
    c=os.path.basename(f)[:-4];d=np.load(f);H=d['H'].astype(float);m=len(H);G=None
    if m<30: continue
    for it in range(10):
        s=spikes(H);s[:4]=0;s[-4:]=0
        for h in HIT.get(c,[]): s[max(0,h-7):h+6]=0
        i,j=np.unravel_index(s.argmax(),s.shape)
        if s[i,j]<5: break
        if it==0: NB+=1
        R.append((round(float(s[i,j]),1),c,P[j][0],int(i+1)))
        if MED or (j>1 and s[i,j]<8): break
        if G is None: G=d['G'].astype(float);G=Ro.from_matrix(G.reshape(-1,3,3)).as_matrix().reshape(G.shape)
        sg=3.+it*.5;w=int(4*sg);G,H=suaviza(B,G,H,[P[j][0]]+([P[j][0].replace('Hand','LowerArmTwist')] if j<2 and P[j][0].replace('Hand','LowerArmTwist') in N_ else []),max(0,i+1-w),min(m-1,i+1+w),sg)
    if G is not None: e=dict(d);e['G'],e['H']=G.astype(np.float32),H;os.remove(f);np.savez(f,**e)
R.sort(reverse=True);print(n,NB,len(R),R[:9],flush=True)
