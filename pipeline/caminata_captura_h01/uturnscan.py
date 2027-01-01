"""find captured half turns: heading change of 150..215 deg in one go, with what the person does before and after. uturnscan.py take ..."""
import sys,os,subprocess,re;sys.path.insert(0,'/home/claude/scripts')
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
P={os.path.basename(p)[:-4]:p for p in open('/tmp/ls.txt').read().split('\n') if p.endswith('.bvh')};D='/home/claude/mocap/cmu/'
def get(q):
    f=D+q+'.bvh'
    if not os.path.exists(f) or os.path.getsize(f)<9999:
        for _ in range(3):
            o=subprocess.run(['git','-C','/home/claude/una-dinosauria/cmu-mocap','show','HEAD:'+P[q]],capture_output=True).stdout
            if len(o)>9999: open(f,'wb').write(o);break
def one(q):
    try:
        from src import Src,np;from scipy.ndimage import gaussian_filter1d as gf
        S=Src(D+q+'.bvh',heading=np.array([0,-1,0.]));J=S.J;h=gf(J['hips'],10,axis=0);v=np.linalg.norm(np.gradient(h[:,:2],axis=0),axis=1)*120;lt=gf(J['Lth']-J['Rth'],8,axis=0);y=np.degrees(np.unwrap(np.arctan2(lt[:,1],lt[:,0])));r=np.gradient(gf(y,8))*120;o=[]
        # segments with |rate|>25 deg/s and same sign, joined over gaps of .35 s
        s=np.where(np.abs(r)>25,np.sign(r),0);i=0;seg=[]
        while i<len(s):
            if s[i]==0: i+=1;continue
            j=i
            while j<len(s) and s[j]==s[i]: j+=1
            if seg and seg[-1][2]==s[i] and i-seg[-1][1]<42: seg[-1][1]=j
            else: seg.append([i,j,s[i]])
            i=j
        for a,b,g in seg:
            dy=y[b-1]-y[a]
            if 145<abs(dy)<225 and b-a<480:
                pa,pb=v[max(0,a-60):a+1].mean(),v[b-1:b+60].mean();dr=np.linalg.norm(h[b-1,:2]-h[a,:2]);o.append(f'{q} n{S.n} {a}-{b} {(b-a)/120:.2f}s {dy:+.0f}° vel antes {pa:.2f} durante min {v[a:b].min():.2f} después {pb:.2f} corre {dr:.2f} m rate {np.abs(r[a:b]).max():.0f}')
        return o
    except Exception as e: return [f'{q} ERR {e}']
if __name__=='__main__':
    Q=[q for a in sys.argv[1:] for q in P if re.fullmatch(a,q)]
    with ThreadPoolExecutor(8) as e: list(e.map(get,Q))
    with ProcessPoolExecutor(4) as e:
        for o in e.map(one,Q): print('\n'.join(o)) if o else None
