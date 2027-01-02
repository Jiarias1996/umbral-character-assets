"""quick numbers without saving: ar_prueba.py 'NN,..' 'clips,..'"""
import sys;sys.path[:0]=['/home/claude/work/V2/armas/sc'];from ar_arma import *;import h_rt,h_estilos,ar_manera,ar_h_arm,ar_punos as PU
from h_tempo import KP,base as tb
ac=lambda H:np.linalg.norm(np.diff(H-H[:,1:2],2,axis=0),axis=2)*14400;S=rbase()
def gg(B,G,H,k): 
    F=FULL[k];q,r=B.armpts(k,*(H[:,B.I[F+x]] for x in('UpperArm','LowerArm','Hand')),G[:,B.I[F+'Hand']]);g=np.minimum(B.gaptrunk(B.totrunk(G,H,q))[0],B.gapthigh(G,H,q))-r;g=g[:,1:6].min(1);return f'{g.min()*1000:.0f}@{g.argmin()}'
for n in sys.argv[1].split(','):
    cf,f=ar_manera.cfgs(n);setup(ar_manera.G[n],cf,f);zero_sights(ar_manera.W[n]['mP'],ar_manera.W[n]['mS']);T=h_rt.target(n);e=ar_h_arm.eye(T,n);print(n,{k:np.round(PU.safe(PU.M[n])[k],3).tolist() for k in'LR'})
    for c in sys.argv[2].split(','):
        if c in PU.CL: d=PU.make(c,PU.M[n]);G,H=d['G'],d['H'];d['keys']=();Gt,Ht,i=h_rt.retarget(d,T,h_estilos.E[n])
        else: b,G,H,x=one(c,ar_manera.A[n]);d=dict(G=G,H=H,keys=KP.get(tb(c),()));d.update({q:b.d[q] for q in('TV','travel') if q in b.d});Gt,Ht,i=ar_h_arm.armed(d,T,h_estilos.E[n],c,e)
        z=ac(Ht);ix=[T.I[j] for j in('LeftLowerArm','RightLowerArm','LeftHand','RightHand')];print('  ',c,'luz fuente',gg(S,G,H,'L'),gg(S,G,H,'R'),'| suyo',gg(T,Gt,Ht,'L'),gg(T,Gt,Ht,'R'),'| acel',[f'{z[:,q].max():.0f}@{z[:,q].argmax()}' for q in ix],{k:v for k,v in i.items() if k in('saca',)})
