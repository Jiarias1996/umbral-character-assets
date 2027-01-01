"""quality of the 19 clips, old against new: slipping of planted feet, floor, sharpest accelerations, knee. qa.py old_dir new_dir"""
import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from polish import *
import glob,os
def q(f):
    d=np.load(f);G,H=d['G'],d['H'];c=clearance(G,H);o={};a=lambda x:np.linalg.norm(np.diff(x,2,axis=0),axis=-1)*14400;o['n']=len(G)-1
    sl_=0;fp=0;kn=0;kk=0
    for s,F in full.items():
        f_,t=I[F+'Foot'],I[F+'Toes'];v,tt=SOLE[s];P=np.einsum('nij,kj,vk->nvi',G[:,f_],RR[f_],v-RH[f_])+H[:,f_][:,None];T=np.einsum('nij,kj,vk->nvi',G[:,t],RR[t],v-RH[t])+H[:,t][:,None];P=np.where(tt[None,:,None],T,P);z=P[:,:,2];m=np.exp(-(z-z.min(1,keepdims=True))/.0015);m/=m.sum(1,keepdims=True);dv=np.linalg.norm(np.diff(P[:,:,:2],axis=0),axis=-1);w=(m[1:]+m[:-1])/2;u=(dv*w).sum(1);st=(c[s][1:]<.004)&(c[s][:-1]<.004);u=np.where(st,u,0);sl_=max(sl_,np.sort(u)[-4]*1000)
        q_=np.degrees(np.arcsin(np.clip(-G[:,f_,2,1],-1,1)));pa=np.abs(np.diff(q_,2))*14400;fp=max(fp,pa.max());x=a(H[:,I[F+'LowerLeg']]);kn=max(kn,x.max());y=knee(H,s);kk=max(kk,np.abs(np.diff(y,2)).max()*14400)
    o.update(desliza=sl_,piso=-min(c['L'].min(),c['R'].min())*1000,pieac=fp/1000,rodac=kn,rodang=kk/1000,pelvis=a(H[:,1]).max(),punta=max(a(H[:,I[F+'Toes']]).max() for F in full.values()),rmin=min(knee(H,s).min() for s in 'LR'));return o
print('%-22s %s'%('clip','desliza mm | entra piso mm | giro pie k°/s2 | rodilla m/s2 | rodilla k°/s2 | pelvis | punta | rodilla min'))
for f in sorted(glob.glob(_v[1]+'/*.npz')):
    k=os.path.basename(f);a,b=q(_v[0]+'/'+k),q(f);print('%-22s '%k[:-4]+' | '.join(f'{a[x]:.1f}>{b[x]:.1f}' for x in a if x!='n'))
