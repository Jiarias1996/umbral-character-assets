"""start / stop scan: speed profile along the path, turning, foot plants, noise"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
from multiprocessing import Pool
def work(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));J=S.J;b,a=butter(3,6/60);h=filtfilt(b,a,J['hips'],axis=0);v=np.linalg.norm(np.gradient(h,axis=0)[:,:2],axis=1)*120
    lat=J['Lth']-J['Rth'];yaw=np.degrees(np.unwrap(np.arctan2(lat[:,1],lat[:,0])));b2,a2=butter(3,8/60);ns=max(float(np.sqrt(np.mean((J[k]-filtfilt(b2,a2,J[k],axis=0))[5:-5]**2))*1000) for k in('Lhand','Rhand','Lft','Rft'))
    o=f'{i} n{S.n} ruido{ns:.1f} v cada .25s: '+' '.join(f'{x:.1f}' for x in v[::30])+'\n     giro: '+' '.join(f'{x-yaw[0]:.0f}' for x in yaw[::60])
    hz=[round(float(J[s+'hand'][:,2].mean()-J['hips'][:,2].mean()),2) for s in'LR'];el=[round(float(ang(J[s+'fa']-J[s+'ua'],J[s+'hand']-J[s+'fa']).mean())) for s in'LR']
    return o+f'\n     manos z rel cadera {hz} codos {el} separación pies inicial {np.linalg.norm((J["Lft"]-J["Rft"])[5]):.2f}'
with Pool(4) as p:
    for o in p.imap(work,sys.argv[1:]): print(o)
