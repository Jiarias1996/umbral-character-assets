"""checks of the fast exits: exact joins with the loop at the exit / entry frame and quality figures next to the clip they come from
rs_chk.py dir refdir [names]"""
import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');import os;os.environ.setdefault('W_','/home/claude/work/P/')
from polish import *
import glob,json,re
from scipy.spatial.transform import Rotation as Ro
W_='/home/claude/work/P/'
src=open('/home/claude/scripts/qa.py').read();exec(src[src.index('def q(f):'):src.index('print(')])
LP={}
def loop(n):
    if n not in LP: d=np.load(W_+f'cmp/{n}.npz');TV=np.array(d['TV']) if 'TV' in d.files else np.array([0,-float(d['travel']),0]);LP[n]=(d['G'],d['H'],TV,len(d['G'])-1)
    return LP[n]
EX={'R1':0,'L1':60,'R2':126,'L2':192};RX={'R1':0,'L1':46}
def ends(k):
    b,t=(k.rsplit('_',1)+[''])[:2] if re.search('_[RL][12]$',k) else (k,'')
    if b=='Walk_Start_Quick': return('Idle',0),('Walk',192)
    if b=='Run_Start': return('Idle',0),('Run',json.load(open('/home/claude/work/RS/runstart.json'))['end'])
    if b.startswith('Walk_Stop'): return('Walk',EX[t]),('Idle',0)
    if b.startswith('Walk_Turn'): return('Walk',EX[t]),('Walk',EX[t])
    if b=='Walk_To_Run': return('Walk',EX[t]),('Run',0 if t[0]=='R' else 46)
    if b=='Run_To_Walk': return('Run',RX[t]),('Walk',0 if t[0]=='R' else 60)
    if b.startswith('Run_Stop'): return('Run',RX[t]),('Idle',0)
def pose(n,f): G,H,TV,L=loop(n);f%=L;return G[f],H[f]-TV*f/L
Zr=lambda a:Ro.from_euler('z',a,degrees=True).as_matrix();sk=[i for i,n in enumerate(N) if n!='Root']
def join(k,d):
    G,H=d['G'],d['H'];a,b=ends(k);y=float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0;Z=Zr(-y);o=[]
    for (g,h),(A,B) in(((G[0],H[0]-H[0,0]),pose(*a)),((Z@G[-1],(H[-1]-H[-1,0])@Z.T),pose(*b))): o.append((np.abs(h-B)[1:].max()*1000,np.degrees(Ro.from_matrix(np.swapaxes(g[sk],1,2)@A[sk]).magnitude()).max()))
    return o
if __name__=='__main__':
    K=_v[2].split(',') if len(_v)>2 else sorted(os.path.basename(f)[:-4] for f in glob.glob(_v[0]+'/*.npz'));m=0
    print('%-26s %s'%('clip','empalme mm/grados | desliza mm/cuadro | entra piso mm | giro pie k°/s2 | rodilla m/s2 | rodilla k°/s2 | pelvis | punta m/s2 | rodilla min ||  clip de origen'))
    for k in K:
        d=np.load(f'{_v[0]}/{k}.npz');j=join(k,d);m=max(m,*[x[0] for x in j]);b=re.sub('_[RL][12]$','',k).replace('_Quick','');r=f'{_v[1]}/{b}.npz';a=q(f'{_v[0]}/{k}.npz');c=q(r) if os.path.exists(r) else {x:np.nan for x in a}
        print('%-26s %.3f/%.3f %.3f/%.3f | '%(k,*j[0],*j[1])+' | '.join(f'{a[x]:.1f}({c[x]:.1f})' for x in a if x!='n'))
    print(len(K),'clips, peor empalme mm',round(float(m),3))
