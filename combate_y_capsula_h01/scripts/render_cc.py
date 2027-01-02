import json,subprocess,time,os,sys
import numpy as np;sys.path.insert(0,'/home/claude/scripts')
from concurrent.futures import ThreadPoolExecutor
W='/home/claude/work/seqc/';L=lambda k:len(np.load(W+k+'.npz')['G']);jobs=[];BLD='/home/claude/work/X/base_2k_expr.blend';R='/home/claude/work/RCC';G=[0,0,1.0,2.3]
CUT=dict(c_sad=[(0,1500),(2040,2640),(3120,4811)],c_rest=[(0,1680),(2640,4001)])   # parts of the long loops that go in the video
def q(k,v,w=320,h=448,st=4,gl=False,per=70):
    fr=[f for a,b in CUT.get(k,[(0,L(k))]) for f in range(a,b,st)];m=max(1,round(len(fr)*(w*h/150000)/per));jobs.extend((k,v,fr[i::m],w,h,gl) for i in range(m))
def go(j):
    k,v,f,w,h,gl=j;s=dict(view=v,frames=f,w=w,h=h,samples=4,threads=1,prop='knife');s.update(dict(glass=G) if gl else {})
    r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/cc_abc.py','C',BLD,W+k+'.npz',f'{R}/{k}_{v}',json.dumps(s)],cwd='/home/claude/work',capture_output=True,text=True)
    print(time.strftime('%H:%M:%S'),k,v,len(f),r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'DONE' in l or 'Error' in l][-1:],flush=True)
from seqn import BL,KL
if sys.argv[1]=='1':
    q('c_desp','cap',448,448,4,True);q('c_sad','cap',448,448,4,True);q('p_pelea','q',576,538);q('p_cuchillo','q',576,538)
    for k in BL: q('v_'+k,'side',st=2);q('n_'+k,'side',st=2)
    for k in KL: q('k_'+k,'q',st=2);q('k_'+k,'side')
    q('c_desp','face',320,320,8);q('c_sad','face',320,320,8)
if sys.argv[1]=='2': q('c_rest','cap',448,448,4,True);q('c_rest','face',320,320,8)
if os.environ.get('REV'): jobs=jobs[::-1]
print(len(jobs),'tandas',sum(len(j[2]) for j in jobs),'cuadros',flush=True)
with ThreadPoolExecutor(int(os.environ.get('NP','4'))) as e: list(e.map(go,jobs))
print('ALLDONE',flush=True)
