"""all the unarmed clips of one human + measurements.   h_todo.py NN [regex]   -> H/NN/cmp, H/NN/medidas.json"""
import sys,os,glob,re,json;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *;import h_estilos
def shinfield(B):
    B.shin={};B.lp={}
    for k,F in FULL.items():
        i=B.I[F+'LowerLeg'];q=B.g(F+'LowerLeg',F+'KneeHelper')>.5;L=(B.P[q]-B.RH[i])@B.RR[i];B.shin[k]=B.field(np.arctan2(L[:,0],L[:,2]),L[:,1],np.hypot(L[:,0],L[:,2]),.02,B.LS[k]-.02);q=np.where((B.g(F+'LowerLeg',F+'KneeHelper',F+'Foot',F+'Toes')>.8)|((B.g(F+'UpperLeg')>.9)&(B.P[:,2]<B.RH[i][2]+.18)))[0];B.lp[k]=np.random.default_rng(4).choice(q,500,replace=False)
def skin(B,G,H,ix):
    o=0;P,W=B.P[ix],B.PW[ix]
    for i in range(len(B.N)):
        w=W[:,i]
        if w.max()<1e-3: continue
        o=o+(np.einsum('nab,vb->nva',G[:,i]@B.RR[i].T,P-B.RH[i])+H[:,i][:,None])*w[None,:,None]
    return o
def legleg(B,G,H):
    g=[]
    for k,o in(('L','R'),('R','L')):
        p=skin(B,G,H,B.lp[k]);F=FULL[o]
        for bn,fl,a,b in(('UpperLeg',B.thigh[o],-.06,B.LT[o]),('LowerLeg',B.shin[o],.02,B.LS[o]-.02)):
            i=B.I[F+bn];l=np.einsum('ncb,nmc->nmb',G[:,i],p-H[:,i][:,None]);r=np.hypot(l[...,0],l[...,2]);lo=.10 if bn=='UpperLeg' else a;ins=(l[...,1]>lo)&(l[...,1]<b);g.append(np.where(ins,r-bil(fl,np.arctan2(l[...,0],l[...,2])/(2*np.pi)*NT,(l[...,1]-a)/(b-a)*(NZ-1)),1.).min(1))
    return np.min(g,0)
