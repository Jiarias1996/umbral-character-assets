"""arms and weapon against the clothes and the thighs, before and after (mm, worst of each clip; only what got worse or is deep)"""
import sys,os,glob;sys.path[:0]=['/home/claude/work/V2/armas/sc','/home/claude/scripts'];import numpy as np,h_rt
from h_rt import FULL,tr,mc
from h_arm import GUNP
def meas(T,p,c):
    d=np.load(p);G,H=d['G'].astype(float)[::3],d['H'].astype(float)[::3];I=T.I;o=[]
    for k,F in FULL.items():
        q,r=T.armpts(k,H[:,I[F+'UpperArm']],H[:,I[F+'LowerArm']],H[:,I[F+'Hand']],G[:,I[F+'Hand']]);g=(np.minimum(T.gaptrunk(T.totrunk(G,H,q))[0],T.gapthigh(G,H,q))-r)[:,1:6].min(1);o.append(g)
    if 'Pistol' in c or 'Shotgun' in c:
        gp=GUNP['P' if 'Pistol' in c else 'S'];gp=gp[2:] if 'Shotgun' in c else gp;s=I['WeaponSocket_R'];q=H[:,s][:,None]+np.einsum('nab,vb->nva',G[:,s],gp);o.append((np.minimum(T.gaptrunk(T.totrunk(G,H,q))[0],T.gapthigh(G,H,q))-.02).min(1))
    return [round(float(x.min()*1000)) for x in o]
for n in sys.argv[1:]:
    T=h_rt.target(n);R=[]
    for f in sorted(glob.glob(f'/home/claude/work/V2/armas/H/{n}/*/*.npz')):
        if '/capas/' in f or 'Injured' in f: continue
        c=os.path.basename(f)[:-4];kd=f.split('/')[-2];a=meas(T,f,c);b=meas(T,f'/home/claude/work/H/{n}/{kd}/{c}.npz',c);R.append((min(x-max(min(y,0),-60) for x,y in zip(a,b)),c,a,b))
    R.sort();print(n,'peor que antes por >12 mm:',sum(r[0]<-12 for r in R),'de',len(R),'|',[(c,a,b) for _,c,a,b in R[:5]]);al=np.array([r[2][:2] for r in R]),np.array([r[3][:2] for r in R]);print('   brazos, mediana del peor cuadro: ahora',np.median(al[0],0),'antes',np.median(al[1],0))
