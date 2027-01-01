"""joins, loop closure, sliding, floor, jerks.   tr_check.py"""
import sys,json;sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts')
from polish import *;from scipy.spatial.transform import Rotation as Ro
C='/home/claude/work/TR/cmp/';NC='/home/claude/work/N/cmp/'
import os;L=lambda k:np.load((C if os.path.exists(C+k+'.npz') else NC)+k+'.npz')
def pose(k,f): d=L(k);G,H=d['G'].astype(float),d['H'].astype(float);f=f%len(G);return G[f],H[f]-H[f,0]
def vel(k,f,cyc):
    d=L(k);H=d['H'].astype(float);n=len(H)-1;f=f%(n+1);a=[1,0,0]
    if cyc and f in(0,n): TV=np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]);return ((H[1]-H[0])+(H[n]-H[n-1]))/2*120
    return (H[f]-H[f-1])*120 if f==n else (H[f+1]-H[f])*120 if f==0 else (H[f+1]-H[f-1])*60
sd=lambda k:int(np.load('/home/claude/work/TR/st/'+k+'.npz')['sale_de'])
J=[('Idle',0,'Idle_Alert_Enter',0),('Idle_Alert_Enter',-1,'Idle_Alert',0),('Idle_Alert',0,'Idle_Alert_Exit',0),('Idle_Alert_Exit',-1,'Idle',0),('Idle',0,'Idle_Look_Around',0),('Idle_Look_Around',-1,'Idle',0),('Idle',0,'Scared_Enter',0),('Scared_Enter',-1,'Scared_Idle',0),('Scared_Idle',sd('Scared_Exit'),'Scared_Exit',0),('Scared_Exit',-1,'Idle',0),('Idle',0,'Injured_Enter',0),('Injured_Enter',-1,'Injured_Idle',0),('Injured_Idle',0,'Injured_Exit',0),('Injured_Exit',-1,'Idle',0),('Idle',0,'Cower_Enter',0),('Cower_Enter',-1,'Cower_Idle',0),('Cower_Idle',sd('Cower_Exit'),'Cower_Exit',0),('Cower_Exit',-1,'Idle',0),
('Idle',0,'Scared_Walk_Start',0),('Scared_Walk_Start',-1,'Scared_Walk',0),('Scared_Walk',0,'Scared_Walk_Stop',0),('Scared_Walk_Stop',-1,'Idle',0),('Injured_Idle',0,'Injured_Walk_Start',0),('Injured_Walk_Start',-1,'Injured_Walk',0),('Injured_Walk',0,'Injured_Walk_Stop',0),('Injured_Walk_Stop',-1,'Injured_Idle',0),('Idle',0,'Limp_Run_Start',0),('Limp_Run_Start',-1,'Limp_Run',0),('Limp_Run',0,'Limp_Run_Stop',0),('Limp_Run_Stop',-1,'Idle',0),('Idle',0,'Scared_Run_Start',0),('Scared_Run_Start',-1,'Scared_Run',0),('Scared_Run',0,'Scared_Run_Stop',0),('Scared_Run_Stop',-1,'Idle',0)]
LOOP={'Idle','Idle_Alert','Scared_Idle','Injured_Idle','Cower_Idle','Scared_Walk','Injured_Walk','Limp_Run','Scared_Run'};out={}
print('UNIONES  grados max / mm max / salto de velocidad max m/s (hueso)')
bad=[i for i,n in enumerate(N) if n!='Root']
for a,fa,b,fb in J:
    (ga,ha),(gb,hb)=pose(a,fa),pose(b,fb);an=np.degrees(np.linalg.norm(Ro.from_matrix(ga[bad]@np.swapaxes(gb[bad],1,2)).as_rotvec(),axis=1));dv=np.linalg.norm(vel(a,fa,a in LOOP)-vel(b,fb,b in LOOP),axis=1);print(f'{a}>{b}: {an.max():.2f} ({N[bad[an.argmax()]]}) {np.linalg.norm(ha-hb,axis=1).max()*1000:.1f} {dv.max():.2f} ({N[dv.argmax()]}) talon-cadera {dv[1]:.2f}');out[f'{a}>{b}']=[round(float(an.max()),2),round(float(np.linalg.norm(ha-hb,axis=1).max()*1000),1),round(float(dv.max()),2)]
print('CLIPS  cierre grados/mm | desliza total mm apoyado L R (peor apoyo) | piso min mm | acel max m/s2: cabeza, mano L, mano R, rodilla L, rodilla R, pelvis')
for f in sorted(os.listdir(C)):
    k=f[:-4];d=L(k);G,H=d['G'].astype(float),d['H'].astype(float);c=clearance(G,H);s_=[]
    for s,F in full.items():
        v,t=SOLE[s];f_,j=I[F+'Foot'],I[F+'Toes'];g=c[s]<.0025;w=0.;i=0;n=len(G)
        lab=np.r_[0,g.astype(int),0];u,e=np.where(np.diff(lab)==1)[0],np.where(np.diff(lab)==-1)[0]
        for x,y in zip(u,e):
            if y-x<8: continue
            # point of the sole that touches, frame by frame: horizontal drift of what is on the floor
            fr=np.arange(x,y);A=np.einsum('nij,kj,vk->nvi',G[fr,f_],RR[f_],v-RH[f_])+H[fr,f_][:,None];B_=np.einsum('nij,kj,vk->nvi',G[fr,j],RR[j],v-RH[j])+H[fr,j][:,None];p=np.where(t[None,:,None],B_,A);z=p[:,:,2];on=(z[1:]<.003)&(z[:-1]<.003);st=np.linalg.norm(np.diff(p[:,:,:2],axis=0),axis=2);m=np.where(on,st,np.nan);q=np.nanmin(np.where(on,st,9),1);q=q[q<8];w=max(w,q.sum()*1000)
        s_.append(round(w,1))
    ac=lambda i:np.linalg.norm(np.diff(H[:,i],2,axis=0),axis=1).max()*14400
    cl='';
    if k in LOOP: TV=np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]);cl=f"{np.degrees(np.linalg.norm(Ro.from_matrix(G[0]@np.swapaxes(G[-1],1,2)).as_rotvec(),axis=1)).max():.2f}/{np.linalg.norm(H[-1]-TV-H[0],axis=1).max()*1000:.1f} vel {np.linalg.norm((H[1]-H[0])-(H[-1]-H[-2]),axis=1).max()*120:.2f}"
    A=[round(ac(I[x])) for x in('Head','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','Hips')];print(k,len(G)-1,cl,'|',s_,'|',{s:round(float(c[s].min()*1000),1) for s in c},'|',A);out[k]=dict(desliza_mm=s_,piso_mm=round(float(min(c[s].min() for s in c)*1000),1),acel=A)
json.dump(out,open('/home/claude/work/TR/medidas.json','w'),indent=1)
