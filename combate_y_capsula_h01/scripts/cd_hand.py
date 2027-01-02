"""prueba de manos contra el vidrio: orientaciones"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cd_lib import *
for k in('palm','ham','knu','slide'):
    for s in'LR':
        x=.18 if s=='L' else -.18;W_,R_=handgoal(s,dict(kind=k,x=x,z=1.4));Y,m=HC[k][s];Z=W_+Y@R_.T;q=rad(Z);print(k,s,'muneca',W_.round(3),'dedos',(R_[:,1]).round(2),'max rad',q.max().round(4),'n<6mm',int((q>RAD-.006).sum()),'z toca',Z[q>RAD-.006].mean(0).round(3))
for s in'LR':
    W_,R_=footgoal(s,dict(x=.05,z=.8));print('pie',s,W_.round(3),(W_-[0,0,0]).round(3))
# lamina: Idle con las manos puestas en cada forma
G=np.repeat(IG[:1],4,0).copy();P=np.repeat(IH[:1,1],4,0).copy();P[:,1]-=.05
for j,k in enumerate(('palm','ham','knu','claw')):
    g=G[j:j+1]
    fg=np.tile(SHAPE[k],(1,1,1,1))
    for s in'LR':
        W_,R_=handgoal(s,dict(kind=k,x=.17 if s=='L' else -.17,z=1.42));g,e=armik(g,P[j:j+1],s,W_[None],R_[None]);print(k,s,'falta',e.round(3))
    g=helpersf(g,fg);G[j]=g[0]
save(CD+'tmp/hand.npz',G,P,cen=Cen.c)
