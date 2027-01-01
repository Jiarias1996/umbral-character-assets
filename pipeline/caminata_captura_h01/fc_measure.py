"""face shape vs the head bone over every clip. fc_measure.py rig.npz out.npz"""
import numpy as np,glob,sys,os
r=np.load(sys.argv[1]);N=[str(x) for x in r['names']];v=r['v'];W=r['W'].astype(float);hd=N.index('Head')
ix=np.where((v[:,2]>1.38)&(np.abs(v[:,0])<.16))[0];V=v[ix];w=W[ix]
us=np.where(w.max(0)>0)[0];H0=r['head'];R0=r['R'].astype(float)
res=np.zeros(len(ix));mean=np.zeros(len(ix));cnt=0;worst=[];rows=[]
fs=sorted(glob.glob('/home/claude/work/P/cmp/*.npz')+glob.glob('/home/claude/work/P/arm/*.npz'))
bf=np.zeros(len(ix),int);bc=np.zeros(len(ix),int)
for c,f in enumerate(fs):
    d=np.load(f);nm=[str(x) for x in d['names']];assert nm==N
    G=d['G'][::4].astype(float);H=d['H'][::4].astype(float);P=np.zeros((len(G),len(ix),3))
    for b in us:
        m=w[:,b]>0
        if m.any():
            A=G[:,b]@R0[b].T; P[:,m]+=w[m,b][None,:,None]*(np.einsum('tij,nj->tni',A,V[m]-H0[b])+H[:,b][:,None])
    Q=np.einsum('tij,tnj->tni',np.swapaxes(G[:,hd]@R0[hd].T,1,2),P-H[:,hd][:,None])+H0[hd]
    e=np.linalg.norm(Q-V,axis=2);mx=e.max(0);k=mx>res;bf[k]=e.argmax(0)[k]*4;bc[k]=c;res=np.maximum(res,mx);mean+=e.sum(0);cnt+=len(G)
    rows.append((os.path.basename(f)[:-4],e))
np.savez(sys.argv[2],ix=ix,res=res,mean=mean/cnt,bf=bf,bc=bc,files=[x[0] for x in rows],clip_max=np.array([x[1].max(0) for x in rows]),clip_fr=np.array([x[1].argmax(0)*4 for x in rows]))
print('clips',len(fs),'poses',cnt)
for z0 in np.arange(1.40,1.74,.02):
    for nmz,mm in(('front',V[:,1]<.03),('back',V[:,1]>=.03)):
        m=(V[:,2]>=z0)&(V[:,2]<z0+.02)&mm
        if m.any():
            wb=w[m].mean(0);t=np.argsort(-wb)[:5]
            print(f'{z0:.2f} {nmz} n{m.sum():4d} max {res[m].max()*1000:6.1f} med {np.median(res[m])*1000:6.1f} mean {mean[m].mean()/cnt*1000:5.2f} |',' '.join(f'{N[q]} {wb[q]:.2f}' for q in t if wb[q]>.005))
