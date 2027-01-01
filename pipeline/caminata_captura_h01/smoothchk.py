import numpy as np,sys,json;sys.path.insert(0,'/home/claude/scripts')
from scipy.spatial.transform import Rotation as Ro
from PIL import Image,ImageDraw
d=np.load(sys.argv[1]);N=[str(x) for x in d['names']];G=d['G'][:-1];H=d['H'][:-1];n=len(G);I={k:i for i,k in enumerate(N)}
def w(R): return np.degrees(Ro.from_matrix(np.einsum('nij,nkj->nik',np.roll(R,-1,0),R)).as_rotvec())*120
S={'Hips':'srcR_hips','UpperChest':'srcR_sp3','Head':'srcR_head','LeftUpperLeg':'srcR_Lth','LeftLowerLeg':'srcR_Lsh','LeftFoot':'srcR_Lft','RightUpperLeg':'srcR_Rth','RightLowerLeg':'srcR_Rsh','RightFoot':'srcR_Rft','LeftUpperArm':'srcR_Lua','LeftLowerArm':'srcR_Lfa','RightUpperArm':'srcR_Rua','RightLowerArm':'srcR_Rfa','LeftHand':None,'RightHand':None,'LeftToes':None,'RightToes':None}
for b,s in S.items():
    a=w(G[:,I[b]]);ac=(np.roll(a,-1,0)-a)*120;an=np.linalg.norm(ac,axis=1);o=f"{b:14s} w {np.linalg.norm(a,axis=1).max():5.0f} acc {an.max():7.0f}@{an.argmax()} p95 {np.percentile(an,95):6.0f}"
    if s: q=w(d[s][:-1]);qc=np.linalg.norm((np.roll(q,-1,0)-q)*120,axis=1)[2:-3];o+=f"   src w {np.linalg.norm(q,axis=1)[2:-3].max():5.0f} acc {qc.max():7.0f} p95 {np.percentile(qc,95):6.0f}"
    print(o)
# curves plot
ks=[('hips z',H[:,I['Hips'],2]-H[:,I['Hips'],2].mean(),d['src_hips'][:-1,2]*float(d['scale'])-d['src_hips'][:,2].mean()*float(d['scale'])),('hips x',H[:,I['Hips'],0]-H[:,I['Hips'],0].mean(),d['src_hips'][:-1,0]*float(d['scale']))]
for s,F in(('L','Left'),('R','Right')): ks.append((s+' ankle z',H[:,I[F+'Foot'],2],d[f'src_{s}ft'][:-1,2]));ks.append((s+' ankle vy',-np.gradient(H[:,I[F+'Foot'],1]),-np.gradient(d[f'src_{s}ft'][:-1,1])))
for s,F in(('L','Left'),('R','Right')):
    for nm,a,b,c,x,y,z in(('knee','UpperLeg','LowerLeg','Foot','th','sh','ft'),('elbow','UpperArm','LowerArm','Hand','ua','fa','hand')):
        from src import ang
        ks.append((s+nm,ang(H[:,I[F+b]]-H[:,I[F+a]],H[:,I[F+c]]-H[:,I[F+b]]),ang(d[f'src_{s}{y}']-d[f'src_{s}{x}'],d[f'src_{s}{z}']-d[f'src_{s}{y}'])[:-1]))
im=Image.new('RGB',(1320,130*len(ks)),'white');D=ImageDraw.Draw(im)
for i,(nm,t,s) in enumerate(ks):
    lo=min(t.min(),s.min());hi=max(t.max(),s.max());f=lambda q:[(k*5,130*i+120-(v-lo)/(hi-lo)*105) for k,v in enumerate(q)]
    D.line(f(s),fill=(160,160,160),width=2);D.line(f(t),fill=(210,40,40),width=2);D.text((4,130*i+3),f'{nm} [{lo:.3f},{hi:.3f}]',fill='black')
im.save(sys.argv[2])
