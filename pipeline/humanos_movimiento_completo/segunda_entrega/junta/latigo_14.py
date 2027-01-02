import sys,os;sys.path.insert(0,'/home/claude/scripts')
from v2_lib import *
D='/home/claude/work/F/14/cmp/';B=body('14');N=[str(x) for x in B.N];ix=[N.index(x) for x in N if x in('RightUpperArm','RightLowerArm','RightHand','RightElbowHelper','RightLowerArmTwist')]
def load(c): d=dict(np.load(D+c+'.npz'));G=d['G'].astype(float);return d,Ro.from_matrix(G.reshape(-1,3,3)).as_matrix().reshape(G.shape),d['H'].astype(float)
def save(c,d,G,H): d['G'],d['H']=G.astype(np.float32),H;p=D+c+'.npz';os.remove(p);np.savez(p,**d)
def smooth(L,a,b,sg):
    q=quat(L);f=gf(q,sg,axis=0,mode='nearest');k=np.arange(len(L));w=np.clip(np.minimum((k-a)/sg,(b-k)/sg),0,1);w=(w*w*(3-2*w))[:,None,None];q=q*(1-w)+f*w;q/=np.linalg.norm(q,axis=-1,keepdims=True);return Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(L.shape)
st=lambda L:[round(float(np.degrees(np.arccos(np.clip((np.trace(tr(L[:-1,j])@L[1:,j],axis1=1,axis2=2)-1)/2,-1,1))).max()),1) for j in range(L.shape[1])]
d,G,H=load('Scared_Run');m=len(G)-1;L=loc(B,G);O=off(B,G,H);T=np.concatenate([L[:m,ix]]*3+[L[:1,ix]]);print(st(T))
for sg in(6.,8.,9.): T=smooth(T,2*m-38,2*m+38,sg)
print(st(T));per=np.concatenate([T[2*m:2*m+m//2],T[m+m//2:2*m+1]]);L[:,ix]=per;g,h=glo(B,L,O,H[:,0]);save('Scared_Run',d,g,h);S=per[0]
for c,end in(('Scared_Run_Start',1),('Scared_Run_Stop',0)):
    d,G,H=load(c);L=loc(B,G);O=off(B,G,H);M=L[:,ix];n=len(M)
    if end: M=np.concatenate([M,np.repeat(M[-1:],40,0)]);M=smooth(M,n-40,n+38,7.);M=smooth(M,n-40,n+38,7.);M=M[:n]
    f=np.arange(n);w=np.clip((f-(n-1-34))/34 if end else 1-f/34,0,1);w=w*w*(3-2*w);e=M[-1 if end else 0]
    for j in range(len(ix)): r=Ro.from_matrix(e[j].T@S[j]).as_rotvec();M[:,j]=M[:,j]@Ro.from_rotvec(r[None]*w[:,None]).as_matrix()
    print(c,st(L[:,ix]),st(M));L[:,ix]=M;g,h=glo(B,L,O,H[:,0]);save(c,d,g,h)
