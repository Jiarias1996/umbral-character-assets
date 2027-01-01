"""walk->run, run->walk and run->stand takes: straight line, steady before and after"""
import sys,subprocess,os,re;sys.path.insert(0,'/home/claude/scripts')
from startscan import *
def evs(h,yaw):
    out=[];V=np.gradient(h,axis=0)[:,:2]*120;v=np.linalg.norm(V,axis=1);v=filtfilt(*butter(2,1.2/60),v);n=len(v)
    for name,lo,hi in(('W2R',(.9,2.0),(2.5,4.6)),('STAND2RUN',(-1,.15),(2.5,4.6))):
        A=(v>lo[0])&(v<lo[1]);B=(v>hi[0])&(v<hi[1]);i=0
        while i<n:
            if not(A[i] and i+1<n and not A[i+1]): i+=1;continue
            j=next((k for k in range(i+1,min(n,i+260)) if B[k]),None)
            if j and v[i:j].min()>lo[0]-.1:
                a=i
                while a>0 and A[a-1]: a-=1
                b=j
                while b+1<n and B[b+1]: b+=1
                pa,pb=max(a,i-130 if lo[0]>0 else i-5),min(b,j+110);d=h[pb,:2]-h[pa,:2];d/=np.linalg.norm(d)+1e-9;lat=np.ptp((h[pa:pb,:2]-h[pa,:2])@np.array([-d[1],d[0]]));hd=np.array([np.sin(yaw[i]),-np.cos(yaw[i])])
                out.append((name,a,i,j,b,v[max(a,i-60):i+1].mean(),v[j:min(b+1,j+110)].max(),lat*100,np.ptp(yaw[pa:pb])*57.3,np.degrees(np.arccos(np.clip(hd@d,-1,1)))))
            i+=1
    return out
def work2(x):
    i,p,desc=x
    try:
        f=f'{T}/{i}.bvh'
        if not os.path.exists(f): open(f,'wb').write(subprocess.run(['git','-C',R,'show','HEAD:'+p],capture_output=True).stdout)
        S=Src(f.replace('100style',''),heading=np.array([0,-1,0.]));J=S.J
        if S.n<150: return ''
        b,a=butter(3,5/60);h=filtfilt(b,a,J['hips'],axis=0);lt=J['Lth']-J['Rth'];yaw=filtfilt(b,a,np.unwrap(np.arctan2(lt[:,1],lt[:,0])));o=''
        for rev in(0,1):
            hh,yy=(h,yaw) if not rev else (h[::-1],yaw[::-1]+np.pi)
            for e in evs(hh,yy):
                nm=e[0] if not rev else {'W2R':'RUN2WALK','STAND2RUN':'RUN2STAND'}[e[0]];F=[S.n-1-q if rev else q for q in e[1:5]]
                if e[7]<35 and e[9]<25: o+=f"{nm} {i} f{sorted(F)}/{S.n} vbajo {e[5]:.2f} vcarrera {e[6]:.2f} desvío {e[7]:.0f}cm giro {e[8]:.0f} rumbo {e[9]:.0f} | {desc[:45]}\n"
        return o
    except Exception as e: return ''
if __name__=='__main__':
    Q=[(l[0],P[l[0].lstrip('0')],l[1]) for l in L if l[0].lstrip('0') in P and re.search(r'walk|run|jog|start|stop|stand|normal|accel',l[1],re.I) and not re.search('zombie|drunk|robot|gorilla|chicken|dinosaur|monkey',l[1],re.I)];print(len(Q),flush=True);r=[]
    with Pool(4) as p:
        for o in p.imap_unordered(work2,Q,chunksize=4): r+=o.strip().split('\n') if o else []
    print('\n'.join(sorted(r)))
