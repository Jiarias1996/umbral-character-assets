"""sequences of the video for walking back, acting while moving and the fast exits. seqtodo.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1];sys.argv=['x','x'];import seqarm as Q;from arma import *
D='/home/claude/work/N/';Q._o=_o;os.makedirs(_o,exist_ok=True)
def chain(parts):
    G=[];H=[];S=[];lab=[];ob=[];oR=[];oP=[];o=np.zeros(3);acc=0.
    for p in parts:
        nm,tx=p[:2];f=D+'cmp/'+nm+'.npz';f=f if os.path.exists(f) else D+'arm/'+nm+'.npz';d=np.load(f);g,h=d['G'],d['H'];n=len(g)-1;a,b=p[2] if len(p)>2 else(0,n);M=E('z',acc);r=h[a,0]*[1,1,0]
        G.append(M@g[a:b]);H.append((h[a:b]-r)@M.T+o);S.append(d['slide'][a:b] if 'slide' in d.files else np.zeros(b-a));lab+=[tx]*(b-a)
        if 'objV' in d.files: ob+=[str(d['obj']) if v else '' for v in d['objV'][a:b]];oR.append(M@d['objR'][a:b]);oP.append((d['objP'][a:b]-r)@M.T+o)
        else: ob+=['']*(b-a);oR.append(np.tile(np.eye(3),(b-a,1,1)));oP.append(np.zeros((b-a,3)))
        o=o+M@((h[b,0]-h[a,0])*[1,1,0])
        if b==n and 'yaw' in d.files: acc+=float(d['yaw'][-1]-d['yaw'][0])
    return np.concatenate(G),np.concatenate(H),np.concatenate(S),lab,dict(obj=np.array(ob),objR=np.concatenate(oR),objP=np.concatenate(oP))
def w(nm,parts,ref=None):
    G,H,s,l,x=chain(parts);Q.write(nm,G,H,s,l,ref);d=dict(np.load(f'{_o}/{nm}.npz'));d.update(x);np.savez(f'{_o}/{nm}.npz',**d);v=np.linalg.norm(np.diff(H[:,I['Hips']],axis=0),axis=1);print('  salto max mm',round(v.max()*1000,1),'en',int(v.argmax()))
def capt():
    a=np.load('/home/claude/work/BK/bw.npz');T=np.array(a['ref_TV']);O={};L=len(a['G'])-1
    for k in a.files:
        if k.startswith('ref_') and k not in('ref_TV','ref_travel'): O[k]=a[k][:L]*.97
        if k.startswith('refR_'): O[k]=a[k][:L]
    return O
w('bl',[('Walk_Back','Caminar hacia atrás')],capt());w('bp',[('Pistol_Aim_Walk_Back','Caminar hacia atrás')]);0 and w('bs',[('Shotgun_Aim_Walk_Back','x')])
w('b0',[('Idle','Quieta',(724,764)),('Walk_Back_Start','Empezar a retroceder'),('Walk_Back','Retroceder'),('Walk_Back_Stop','Frenar'),('Idle','Quieta',(0,40))])
0 and w('mp',[('Pistol_Aim_Walk_Fire','Disparar caminando',(0,260)),('Pistol_Aim_Walk_Back_Start' if 0 else 'Pistol_Aim_Walk','Caminar apuntando',(260,261)),('Pistol_Aim_Walk_Reload','Recargar caminando')])
w('mb',[('Pistol_Aim_Walk_Back_Fire','Disparar retrocediendo'),('Pistol_Aim_Walk_Back_Reload','Recargar retrocediendo')])
w('ms',[('Shotgun_Aim_Walk_Back_Fire_Pump','Disparar y bombear retrocediendo'),('Shotgun_Aim_Walk_Back_Load','Cargar un cartucho retrocediendo')]);w('ml',[('Shotgun_Aim_Strafe_Left_Fire_Pump','Disparar y bombear de costado')]*2)
W,R=('Walk','x',(200,261)),('Run','x',(0,90))
def dos(k,t,a,b): w(k+'a',a);w(k+'b',b);open(f'{_o}/{k}.txt','w').write(t)
i0=('Walk','x',(0,8));o=8
dos('f1','Frenar caminando',[W,i0,('Walk','w',(8,261)),('Walk_Stop','o'),('Idle','o',(0,60))],[W,i0,('Walk','w',(8,60)),('Walk_Stop_Quick_L1','o'),('Idle','o',(0,300))])
dos('f2','Frenar la carrera',[R,('Run','x',(0,4)),('Run','w',(4,90)),('Run_Stop','o'),('Idle','o',(0,40))],[R,('Run','x',(0,4)),('Run','w',(4,46)),('Run_Stop_Quick_L1','o'),('Idle','o',(0,300))])
dos('f3','Girar 90° caminando',[W,i0,('Walk','w',(8,261)),('Walk_Turn_Right_90','o'),('Walk','o',(0,60))],[W,i0,('Walk','w',(8,60)),('Walk_Turn_Right_90_L1','o'),('Walk','o',(60,261)),('Walk','o',(0,100))])
dos('f4','De quieta a correr',[('Idle','x',(714,764)),('Walk_Start','o'),('Walk_To_Run','o'),('Run','o')],[('Idle','x',(714,764)),('Run_Start','o')]+[('Run','o')]*5)
