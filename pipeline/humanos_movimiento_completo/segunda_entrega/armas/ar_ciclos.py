"""average walking / running cycle of each 100STYLE manner (same actor), phase 0 = left heel strike, .5 = right: heading-relative trunk, neck, head; arms in the chest. -> tmp/ciclos.npz"""
import sys,csv;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from src import Src,unit
from scipy.spatial.transform import Rotation as Ro
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d as gf
B='/home/claude/mocap/100style_all/';cuts={r['STYLE_NAME']:r for r in csv.DictReader(open(B+'Frame_Cuts.csv'))};NP=120
def frm(y,x): y=unit(y);x=unit(x-(x*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
O={}
TM=float(sys.argv[2]) if len(sys.argv)>2 else 24
for st in sys.argv[1].split(','):
    for k in('FW','FR'):
        c=cuts[st];a,b=int(c[k+'_START']),int(c[k+'_STOP']);S=Src(f'{B}{st}/{st}_{k}.bvh',a,b,heading=np.array([0,-1,0.]));J,R=S.J,S.R;f=S.fps
        lat=gf((J['Lth']-J['Rth'])[:,:2],.5*f,axis=0);yaw=np.unwrap(np.arctan2(lat[:,1],lat[:,0]));Z=Ro.from_euler('z',-yaw[:,None]).as_matrix();hp=gf(J['hips'][:,:2],.4*f,axis=0);sp=np.linalg.norm(np.gradient(hp,axis=0),axis=1)*f;tr_=np.abs(gf(np.gradient(yaw)*f,.6*f))
        d=np.einsum('nij,nj->ni',Z,J['Lft']-J['Rft']);d=-gf(d[:,1],2);pk=find_peaks(d,distance=int((.7 if k=='FW' else .45)*f),prominence=.15)[0];pr=find_peaks(-d,distance=int((.7 if k=='FW' else .45)*f),prominence=.15)[0]
        q={'T':Z@R['sp3'],'N':Z@R['neck'],'D':Z@R['head'],'H':Z@R['hips']};Tt=np.swapaxes(R['sp3'],1,2);X={};sc={}
        for s in'LR':
            u=J[s+'fa']-J[s+'ua'];w=J[s+'hand']-J[s+'fa'];h=np.cross(u,w);lh=np.einsum('nij,nj->ni',np.swapaxes(R[s+'ua'],1,2),h);wg=np.linalg.norm(h,axis=1);ax=unit(lh[wg>np.percentile(wg,40)].sum(0));hx=np.einsum('nij,j->ni',R[s+'ua'],ax);q[s+'u']=Tt@frm(u,hx);q[s+'f']=Tt@frm(w,hx);q[s+'c']=Tt@R[s+'cla']
        out={x:[] for x in q};clr=[];g=np.linspace(0,1,NP+1);n=0;L=[]
        z0=min(np.percentile(J['Ltoe'][:,2],2),np.percentile(J['Rtoe'][:,2],2));leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1));bob=[]
        for i,j in zip(pk,pk[1:]):
            m=pr[(pr>i)&(pr<j)]
            if len(m)!=1 or tr_[i:j].mean()>np.radians(TM) or sp[i:j].min()<.45*np.median(sp) or j-i>1.5*np.median(np.diff(pk)): continue
            t=np.interp(g,[0,.5,1],[i,m[0],j]);i0=np.minimum(t.astype(int),S.n-2);w_=t-i0
            for x,M in q.items(): out[x].append(M[i0]*(1-w_)[:,None,None]+M[i0+1]*w_[:,None,None])
            clr.append([np.percentile(J[s+'ft'][i:j,2],97)-np.percentile(J[s+'ft'][i:j,2],10) for s in'LR']+[np.percentile(J[s+'toe'][i:j,2],97)-z0 for s in'LR']);bob.append(np.ptp(J['hips'][i:j,2]));L.append(j-i);n+=1
        for x in q:
            M=np.mean(out[x],0);e=(M[-1]-M[0]);M=M-np.linspace(-.5,.5,NP+1)[:,None,None]*e;u,_,v=np.linalg.svd(M);O[f'{st}_{k}_{x}']=u@v
        O[f'{st}_{k}_m']=np.r_[np.mean(clr,0)/leg,np.mean(bob)/leg,np.mean(L)/f];print(st,k,'ciclos',n,'tobillo/punta L,R',np.round(np.mean(clr,0)/leg,3),'vaiven',round(float(np.mean(bob)/leg),3),'s',round(float(np.mean(L)/f),2),flush=True)
np.savez('/home/claude/work/V2/armas/tmp/ciclos.npz',**O)
