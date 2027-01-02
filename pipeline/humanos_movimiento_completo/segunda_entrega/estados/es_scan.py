import sys,os;sys.path.insert(0,'/home/claude/scripts')
from src import *
from tr_stick import path as p0
def path(i):
    p=p0(i)
    if p: return p
    return f'/home/claude/mocap/100style_all/{i.rsplit("_",1)[0]}/{i}.bvh'
idx={l.split('\t')[0]:l.split('\t')[1].strip() for l in open('/home/claude/mocap/cmu_index.txt',errors='replace') if '\t' in l}
for i in sys.argv[1:]:
    try: S=Src(path(i),heading=np.array([0,-1,0.]))
    except Exception as e: print(i,repr(e)[:60]);continue
    f=S.fps;J=S.J;v=lambda a:np.linalg.norm(np.gradient(a,axis=0),axis=1)*f
    fv=np.maximum(v(J['Ltoe']),v(J['Rtoe']));st=fv>.25;n=S.n;k=max(1,int(f//4))
    # planted stretches
    from scipy.ndimage import binary_closing,binary_opening
    st=binary_closing(st,np.ones(int(f*.2)));r=[];a=0
    for x in range(n+1):
        if x==n or st[x]:
            if x-a>2.0*f: r.append((a,x))
            a=x+1
    hz=J['hips'][:,2];h=np.linalg.norm(J['hips'][-1,:2]-J['hips'][0,:2])
    hr=Ro=None
    from scipy.spatial.transform import Rotation as Ro
    hv=np.degrees(np.linalg.norm(Ro.from_matrix(S.R['head'][1:]@np.swapaxes(S.R['head'][:-1],1,2)).as_rotvec(),axis=1)).mean()*f
    print(i,idx.get(i,'')[:24],f'{n/f:.1f}s fps{f} | cabeza {hv:.0f}gr/s manos {v(J["Lhand"]).mean():.2f} {v(J["Rhand"]).mean():.2f} m/s | quieto:',' '.join(f'{a}-{b}({(b-a)/f:.1f})' for a,b in r)[:170])
