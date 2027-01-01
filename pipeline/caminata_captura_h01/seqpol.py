"""before / after sequences for the polishing video. seqpol.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');_o=sys.argv[1];sys.argv=['x','x'];import seqarm as Q;from arma import *
W0='/home/claude/work/'
def chain(dr,parts,refs=None):
    Q.A_=dr;G,H,sl_,lab=Q.chain_(parts);ob=[];oR=[];oP=[];o=np.zeros(3);acc=0.
    for p in parts:
        d=np.load(dr+p[0]+'.npz');n=len(d['G'])-1;a,b=p[2] if len(p)>2 else(0,n);M=E('z',acc);r=d['H'][0,0]*[1,1,0]
        if 'obj' in d.files: ob+=[str(d['obj']) if v else '' for v in d['objV'][a:b]];oR.append(M@d['objR'][a:b]);oP.append((d['objP'][a:b]-r)@M.T+o)
        else: ob+=['']*(b-a);oR.append(np.tile(np.eye(3),(b-a,1,1)));oP.append(np.zeros((b-a,3)))
        o=o+M@((d['H'][n,0]-d['H'][0,0])*[1,1,0]);acc+=float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0.
    return G,H,sl_,lab,dict(obj=np.array(ob),objR=np.concatenate(oR),objP=np.concatenate(oP))
def cap(k,rep):
    d=np.load(W0+k+'.npz');L=len(d['G'])-1;T=np.array(d['ref_TV']) if 'ref_TV' in d.files else np.array([0,-float(d['ref_travel']),0]);O={}
    for x in d.files:
        if x.startswith('ref_') and x not in('ref_TV','ref_travel'): O[x]=np.concatenate([d[x][:L]+r*T for r in range(rep)])*.97
        if x.startswith('refR_'): O[x]=np.concatenate([d[x][:L]]*rep)
    return O
def w(nm,c,ref=None):
    G,H,s,l,x=c;Q._o=_o;Q.write(nm,G,H,s,l,{**x,**ref} if ref else None)
    d=dict(np.load(f'{_o}/{nm}.npz'));d.update(x);np.savez(f'{_o}/{nm}.npz',**d)
os.makedirs(_o,exist_ok=True);A,B=W0+'cmp/',W0+'P/cmp/'
for n,dr in(('a',A),('b',B)):
    w('wk'+n,chain(dr,[('Walk','Caminar')]),cap('c0702',1));w('rn'+n,chain(dr,[('Run','Correr')]*3),cap('r0907',3))
    w('sq'+n,chain(dr,[('Walk_Start','Arrancar'),('Walk','Caminar'),('Walk_To_Run','Pasar a correr'),('Run','Correr'),('Run_Stop','Frenar la carrera'),('Turn_Left_90','Girar 90°'),('Turn_Right_180','Media vuelta')]))
    w('tw'+n,chain(dr,[('Walk_Start','Arrancar',(200,320)),('Walk_Turn_Left_180','Media vuelta caminando'),('Walk_Stop','Frenar')]))
D=W0+'P/arm/'
w('pr',chain(D,[('Pistol_Raise','Levantar'),('Pistol_Aim_Fire','Disparar'),('Pistol_Aim_Reload','Recargar')]));w('sg',chain(D,[('Shotgun_Raise','Levantar'),('Shotgun_Aim_Fire','Disparar'),('Shotgun_Aim_Pump','Bombear'),('Shotgun_Aim_Load','Cargar un cartucho')]))
w('sw',chain(D,[('Shotgun_Aim_Walk','Caminar apuntando')]))
