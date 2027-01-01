"""sequences for the weapons video: chained armed clips in world space and the capture beside them. seqarm.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1];sys.argv=['x'];from arma import *;from src import Src
import json
A_='/home/claude/work/arm/';RK=['hips','sp1','sp2','sp3','neck','neck1','head','headend']+[s+k for s in'LR' for k in('cla','ua','fa','hand','th','sh','ft','toe','toeend')];RO=['hips','sp3','head']
def chain_(parts):
    G=[];H=[];sl_=[];lab=[];o=np.zeros(3);acc=0.
    for p in parts:
        nm,tx=p[:2];d=np.load(A_+nm+'.npz');g,h=d['G'],d['H'];M=E('z',acc);n=len(g)-1;a,b=p[2] if len(p)>2 else(0,n);r=h[0,0]*[1,1,0];G.append(M@g[a:b]);H.append((h[a:b]-r)@M.T+o);sl_.append(d['slide'][a:b] if 'slide' in d.files else np.zeros(b-a));lab+=[tx]*(b-a);o=o+M@((h[n,0]-h[0,0])*[1,1,0]);acc+=float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0.
    return np.concatenate(G),np.concatenate(H),np.concatenate(sl_),lab
def ref_(path,ix,scale=1.,face=None,h0=0):
    """capture sampled at fractional frames, rotated to face -Y"""
    s=Src(path,heading=np.array([0,-1,0.]));i0=np.clip(np.floor(ix).astype(int),0,s.n-2);w=(ix-i0)[:,None];a,b=int(ix[0]),int(ix[-1]);hp=(s.J['Lth']+s.J['Rth'])/2
    if face is None: v=hp[b]-hp[a];c=-np.arctan2(v[0],-v[1])
    else: l=s.J['Lth'][face]-s.J['Rth'][face];c=-np.arctan2(l[1],l[0])
    M=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);o=hp[a]*[1,1,0];O={}
    for k in RK: O['ref_'+k]=((s.J[k][i0]*(1-w)+s.J[k][i0+1]*w)-o)@M.T*scale
    for k in RO: O['refR_'+k]=M@s.R[k][i0]
    return O
def write(name,G,H,sld,lab,ref=None,aim=None):
    n=len(G);hp=H[:,I['Hips']];cam=np.c_[gf(hp[:,:2],16,axis=0,mode='nearest'),np.zeros(n)];R=ref or{};ex_={}
    if ref: ex_['camA']=np.c_[gf(R['ref_hips'][:,:2],16,axis=0,mode='nearest'),np.zeros(n)]
    np.savez(f'{_o}/{name}.npz',names=N,G=G,H=H,slide=sld,fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=cam,lab=lab,**R,**ex_);print(name,n,round(n/120,2),'s')
def strikes(ft,hip,fw):
    from scipy.signal import find_peaks
    return find_peaks(gf(((ft-hip)*fw).sum(1),3),distance=40,prominence=.1)[0]
if __name__=='__main__':
    os.makedirs(_o,exist_ok=True)
    # 1 walking, next to the armed person of 100STYLE, same foot at the same time
    p='/home/claude/mocap/100style/Swat_FW.bvh';s=Src(p,heading=np.array([0,-1,0.]));hp=(s.J['Lth']+s.J['Rth'])/2;c=[];W=150
    for a in range(200,s.n-W-60,5):
        q=hp[a:a+W:10,:2];v=q[-1]-q[0];L=np.linalg.norm(v);u=v/L;dv=np.abs((q-q[0])@np.array([-u[1],u[0]])).max();sp=np.linalg.norm(np.diff(q,axis=0),axis=1)*6;fc=s.J['Lth'][a+W//2]-s.J['Rth'][a+W//2];fc=np.array([fc[1],-fc[0]])/np.linalg.norm(fc[:2]);c.append((dv+sp.std()*.5+(9 if sp.min()<.8 or fc@u<.9 else 0),a,L/(W/60),dv))
    c.sort();A=[c[0]];A.append([x for x in c if abs(x[1]-A[0][1])>W][0]);print('tramos Swat',A)
    for nm,clip,tx,(_,a,*_r) in zip(('wa1','wa2'),('Shotgun_Low_Walk','Shotgun_Aim_Walk'),('Caminar con el arma baja','Caminar apuntando'),A):
        v=hp[a+W]-hp[a];fw=v/np.linalg.norm(v);sk=strikes(s.J['Lft'][a-40:a+W+40],hp[a-40:a+W+40],fw)+a-40;G,H,sl0,lab=chain_([(clip,tx)]);wk=strikes(H[:,I['LeftFoot']],H[:,I['Hips']],np.array([0,-1,0.]));r=(sk[-1]-sk[0])/(len(sk)-1)/130.5;k=int(np.argmin(np.abs(sk-(a+W*.25))));print(sk,wk,r);write(nm,G,H,sl0,lab,ref_(p,sk[k]+(np.arange(len(G))-wk[0])*r))
    # 2 shotgun, next to the person who shoulders, fires, pumps and lowers a long gun
    G,H,sl0,lab=chain_([('Shotgun_Raise','Levantar la escopeta'),('Shotgun_Aim_Fire','Disparar'),('Shotgun_Aim_Pump','Bombear'),('Shotgun_Lower','Bajar')]);ix=np.concatenate([np.linspace(a_,b_,k,endpoint=False) for a_,b_,k in((190,244,54),(292,319,54),(368,410,66),(422,488,66))]);write('wb',G,H,sl0,lab,ref_('/home/claude/mocap/cmu/79_96.bvh',ix,face=100))
    # 3, 4 chains
    al=lambda n:len(np.load(A_+n+'.npz')['G'])-1
    G,H,sl0,lab=chain_([('Pistol_Raise','Levantar'),('Pistol_Aim_Fire','Disparar'),('Pistol_Aim_Fire','Disparar'),('Pistol_Aim_Walk_Start','Arrancar apuntando'),('Pistol_Aim_Walk','Caminar apuntando'),('Pistol_Aim_Walk_Turn_Left_90','Girar 90° apuntando'),('Pistol_Aim_Walk_Stop','Frenar apuntando'),('Pistol_Aim_Reload','Recargar'),('Pistol_Lower','Bajar')]);write('wp',G,H,sl0,lab)
    G,H,sl0,lab=chain_([('Shotgun_Low_Walk_Start','Arrancar'),('Shotgun_Low_Walk_To_Run','Pasar a correr'),('Shotgun_Low_Run','Correr'),('Shotgun_Low_Run_Stop','Frenar la carrera'),('Shotgun_Raise','Levantar'),('Shotgun_Aim_Turn_Right_180','Media vuelta apuntando'),('Shotgun_Aim_Fire','Disparar'),('Shotgun_Aim_Pump','Bombear'),('Shotgun_Aim_Load','Cargar un cartucho'),('Shotgun_Lower','Bajar')]);write('ws',G,H,sl0,lab)
    for k,c in dict(c1='Pistol_Aim_Strafe_Left',c2='Pistol_Aim_Strafe_Right',c3='Pistol_Aim_Stealth',c4='Shotgun_Aim_Strafe_Left',c5='Shotgun_Aim_Strafe_Right',c6='Shotgun_Aim_Stealth',c7='Pistol_Low_Run',c8='Pistol_Low_Stealth',c9='Shotgun_Low_Stealth').items(): write(k,*chain_([(c,c)]*(3 if al(c)<200 else 2)))
