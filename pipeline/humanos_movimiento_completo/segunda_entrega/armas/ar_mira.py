"""does the weapon really point, is the eye over it, are the hands on it, is the stock in the shoulder: delivered clips"""
import sys,os;sys.path[:0]=['/home/claude/work/V2/armas/sc','/home/claude/scripts'];import numpy as np,h_rt,h_arm,glob
from h_rt import mv,mc,tr
V='/home/claude/work/V2/armas/H/'
for n in sys.argv[1:]:
    T=h_rt.target(n);J=T.I;e=h_arm.eye(T,n);r={}
    for w in('Pistol','Shotgun'):
        o=[]
        for f in sorted(glob.glob(f'{V}{n}/arm/{w}_Aim_*.npz')):
            c=os.path.basename(f)[:-4]
            if any(x in c for x in('Reload','Load','Fire','Pump')): continue
            d=np.load(f);G,H=d['G'].astype(float),d['H'].astype(float);R=G[:,J['WeaponSocket_R']];p=H[:,J['WeaponSocket_R']];E=h_arm.pt(T,G,H,'Head',e);Z=G[:,0]@T.RR[0].T;fw=mv(tr(Z),R[:,:,1]);y=np.degrees(np.arctan2(fw[:,0],-fw[:,1]));pi=np.degrees(np.arcsin(fw[:,2]));x=mv(tr(R),E-p);gz=mc(G[:,J['Head']]@T.RR[J['Head']].T,np.array([0,-1.,0]));ga=np.degrees(np.arccos(np.clip((gz*R[:,:,1]).sum(1),-1,1)))
            KL=mc(G[:,J['LeftHand']]@T.RR[J['LeftHand']].T,h_arm.knuck(T,'L'))+H[:,J['LeftHand']];l=mv(tr(R),KL-p);sh=mv(tr(R),H[:,J['RightUpperArm']]-p);o.append((c,np.ptp(y) if 'Turn' not in c else 0,np.abs(pi).max(),x[:,0].mean(),x[:,2].mean(),ga.max(),np.ptp(l,axis=0).max(),l.mean(0),sh.mean(0)))
        i=next(q for q in o if q[0].endswith('Aim_Idle'));print(n,w,'caño en quieto sube/baja máx %.1f° | ojo: %.0f mm al costado, %.0f mm arriba | mirada-caño %.0f° (peor clip %.0f° %s)'%(i[2],i[3]*1000,i[4]*1000,i[5],max(q[5] for q in o),max(o,key=lambda q:q[5])[0]),'| mano izq se corre en el arma máx %.1f mm (%s)'%max((q[6]*1000,q[0]) for q in o),'| mano izq',np.round(i[7],3),'hombro',np.round(i[8],2))
