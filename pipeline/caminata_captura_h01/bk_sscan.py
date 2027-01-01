"""standing -> walking backwards and back to standing, in every candidate take"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import bk_scan;from bk_scan import *
def work(i):
    S=Src(path(i),heading=np.array([0,-1,0.]));J=S.J;fp=S.fps;b,a=butter(3,5/(fp/2));h=filtfilt(b,a,J['hips'],axis=0);lat=J['Lth']-J['Rth'];yaw=filtfilt(b,a,np.unwrap(np.arctan2(lat[:,1],lat[:,0])));v=np.gradient(h,axis=0)*fp;vf=v[:,0]*np.sin(yaw)-v[:,1]*np.cos(yaw);sp=np.linalg.norm(v[:,:2],axis=1);k=int(1.2*fp);o='';n=S.n
    st=sp<.08;r=[];j=0
    while j<n:
        if st[j]:
            e=j
            while e<n and st[e]: e+=1
            r.append((j,e));j=e
        else: j+=1
    for x,y in r:
        if y+2*k<n and (y-x)>.15*fp:
            w=vf[y:y+2*k]
            if w.max()<.12 and w[k:].mean()<-.4: o+=f'   ARRANCA {i} quieto {x}-{y} ({(y-x)/fp:.2f}s) v {w[k:].mean():.2f} giro {np.degrees(np.ptp(yaw[y:y+2*k])):.0f} vmax {vf[y:y+3*k].min():.2f}\n'
        if x-2*k>0 and (y-x)>.15*fp:
            w=vf[x-2*k:x]
            if w.max()<.12 and w[:k].mean()<-.4: o+=f'   PARA    {i} quieto {x}-{y} ({(y-x)/fp:.2f}s) v {w[:k].mean():.2f} giro {np.degrees(np.ptp(yaw[x-2*k:x])):.0f}\n'
    return o
if __name__=='__main__':
    Q='09_12 36_02 36_03 36_09 40_02 40_03 40_04 40_05 41_02 41_03 41_04 41_05 41_06 69_34 69_35 69_36 69_37 69_38 69_39 69_40 69_41 69_50 69_51 69_52 69_53 69_54 69_55 76_01 76_02 76_09 76_11 111_01 113_01 132_13 136_25 136_26 xs:Neutral_BW xs:Swat_BW xs:Swat_BR xs:Neutral_TR1 xs:Swat_TR1'.split()
    with Pool(2) as p:
        for o in p.imap(work,Q): print(o,end='',flush=True)
    for i in('113_01','111_01','136_25','136_26'):
        S=Src(path(i),heading=np.array([0,-1,0.]));h=S.J['hips'];v=np.linalg.norm(np.gradient(h,axis=0)[:,:2],axis=1)*S.fps;print(i,S.n,'velocidad cada 40',v[::40].round(2))
