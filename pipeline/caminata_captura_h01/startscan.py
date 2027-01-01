import sys,subprocess,os,re;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.signal import butter,filtfilt
from multiprocessing import Pool
R='/home/claude/una-dinosauria/cmu-mocap';T='/home/claude/mocap/scan';os.makedirs(T,exist_ok=True)
def ev(h,yaw,z,rev):
    out=[];v=np.linalg.norm(np.gradient(h,axis=0)[:,:2],axis=1)*120;n=len(v);still=v<.07;i=0
    while i<n:
        if not still[i]: i+=1;continue
        j=i
        while j<n and still[j]: j+=1
        if j-i>=24 and j+220<=n:
            w=slice(j,j+220);vm=v[j+100:j+220]
            if vm.min()>.75 and vm.mean()>.95:
                d=h[j+219,:2]-h[j,:2];d/=np.linalg.norm(d);p=(h[w,:2]-h[j,:2]);lat=np.abs(p@np.array([-d[1],d[0]])).max();head=np.array([np.sin(yaw[j]),-np.cos(yaw[j])]);off=np.degrees(np.arccos(np.clip(head@d,-1,1)))
                out.append((j,j-i,vm.mean(),lat*100,np.ptp(yaw[w])*57.3,off,int(np.argmax(v[j:]>.9*vm.mean()))))
        i=j
    return out
def work(x):
    i,p,desc=x
    try:
        f=f'{T}/{i}.bvh'
        if not os.path.exists(f): open(f,'wb').write(subprocess.run(['git','-C',R,'show','HEAD:'+p],capture_output=True).stdout)
        S=Src(f.replace('100style',''),heading=np.array([0,-1,0.]));J=S.J
        if S.n<300: return ''
        b,a=butter(3,5/60);h=filtfilt(b,a,J['hips'],axis=0);lt=J['Lth']-J['Rth'];yaw=filtfilt(b,a,np.unwrap(np.arctan2(lt[:,1],lt[:,0])));o=''
        for rev in(0,1):
            hh,yy=(h,yaw) if not rev else (h[::-1],yaw[::-1]+np.pi)
            for e in ev(hh,yy,0,rev):
                if e[3]<14 and e[5]<25: o+=f"{'PARA ' if rev else 'ARRANCA'} {i} f{(S.n-1-e[0]) if rev else e[0]}/{S.n} quieto {e[1]} v{e[2]:.2f} desvío {e[3]:.0f}cm giro {e[4]:.0f} rumbo {e[5]:.0f} hasta 90% {e[6]} | {desc[:50]}\n"
        return o
    except Exception as e: return ''
L=[l.rstrip('\n').split('\t') for l in open('/home/claude/mocap/cmu_index.txt',errors='ignore') if re.match(r'^\d+_\d+\t',l)]
P={os.path.basename(p)[:-4].lstrip('0'):p for p in open('/tmp/ls.txt').read().split('\n') if p.endswith('.bvh')}
Q=[(l[0],P[l[0].lstrip('0')],l[1]) for l in L if l[0].lstrip('0') in P and re.search(r'walk|navig|start|stop|pick|stand|stroll|wander|normal',l[1],re.I)]
if __name__=='__main__':
    print(len(Q),'tomas',flush=True);r=[]
    with Pool(4) as p:
        for o in p.imap_unordered(work,Q,chunksize=4): r+=o.strip().split('\n') if o else []
    print('\n'.join(sorted(r)))
