import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_build import *
i=I['WeaponSocket_R'];S=RR[i];O=RH[i];print('parent',N[par[i]])
loc=lambda p:(np.asarray(p)-O)@S
for b in ['RightLowerArm','RightHand']+[N[k] for k in FING if N[k].startswith('Right')]: print(b,(loc(hd(b))*1000).round(0),'tail',(loc(AR[I[b]])*1000).round(0))
print('hand axes in socket',(S.T@RR[I['RightHand']]).round(2));print('forearm y in socket',(S.T@RR[I['RightLowerArm']]).round(2))
q=np.where((DOM==I['RightHand']))[0];p=loc(V[q])*1000;print('hand verts',len(q),p.min(0),p.max(0))
R=IH[0][i];print('idle socket axes world\n',IG[0,i].round(2))
for k in('Index','Middle','Ring','Little','Thumb'):
    for s in(('Proximal','Intermediate','Distal') if k!='Thumb' else('Metacarpal','Proximal','Distal')): 
        j=I['Right'+k+s];q=np.where(DOM==j)[0];print(k,s,len(q),'L',np.linalg.norm(AR[j]-RH[j]).round(3))
