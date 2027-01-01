import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from gait import metrics
from scipy.signal import find_peaks
B=BVH('/home/claude/mocap/100style/Neutral_FW.bvh',0.01);P=B.P;h=P[:,0][:,[0,2]];fps=60
v=np.gradient(h,axis=0)*fps;k=75;vs=np.stack([np.convolve(v[:,i],np.ones(k)/k,'same') for i in(0,1)],1);sp=np.linalg.norm(vs,axis=1);hd=np.unwrap(np.arctan2(vs[:,0],vs[:,1]));w=np.abs(np.gradient(hd))*fps
ok=(sp>.55)&(np.convolve(w,np.ones(30)/30,'same')<np.radians(13));ok[:327]=0
i=0;segs=[]
while i<len(ok):
    if ok[i]:
        j=i
        while j<len(ok) and ok[j]: j+=1
        if j-i>150: segs.append((i,j))
        i=j
    i+=1
for a,b in segs:
    S=Src('/home/claude/mocap/100style/Neutral_FW.bvh',a,b);r,ev=metrics(S.J,60)
    def e(s): 
        R=np.einsum('nji,njk->nik',S.R['sp3'],S.R[s+'cla']);return np.degrees([np.ptp(np.arcsin(np.clip(R[:,2,0],-1,1))),np.ptp(np.arcsin(np.clip(R[:,1,0],-1,1)))]).round(1)
    print(a,b,round((b-a)/60,1),' '.join(f"{k}={v[0]:.0f}/{v[1]:.0f}" if isinstance(v,tuple) and 'sk' not in k else (f"{k}={v:.2f}" if not isinstance(v,tuple) else f"{k}={v[0]:.2f}") for k,v in r.items()),'cla',e('L'),e('R'),len(ev['L'][0]))
