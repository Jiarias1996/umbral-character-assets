import numpy as np,json,sys,subprocess;sys.path.insert(0,'/home/claude/scripts')
from src import ang
from concurrent.futures import ThreadPoolExecutor
base=json.load(open('/home/claude/work/r0907.json'));L=base['L']
def run(i,kw):
    c=json.loads(json.dumps(base));c['leg'].update(kw);json.dump(c,open(f'/tmp/q{i}.json','w'));r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/retarget.py',f'/tmp/q{i}.json',f'/tmp/q{i}.npz'],capture_output=True,text=True)
    if r.returncode: return r.stderr[-300:]
    d=np.load(f'/tmp/q{i}.npz');N=[str(x) for x in d['names']];H=d['H'];ev=json.loads(str(d['ev']));o=f"v{float(d['travel'])/L*120:.2f} ";h=d['ref_hips'][:L,2];p=H[:L,N.index('Hips'),2]
    o+=f"bob {np.ptp(p)*100:.1f}/{np.ptp(h)*100:.1f} corr {np.corrcoef(h,p)[0,1]:.3f} acc {np.abs(np.diff(p,2)).max()/np.abs(np.diff(h,2)).max():.2f}"
    for s,F in(('L','Left'),('R','Right')):
        k=ang(H[:,N.index(F+'LowerLeg')]-H[:,N.index(F+'UpperLeg')],H[:,N.index(F+'Foot')]-H[:,N.index(F+'LowerLeg')])[:L];ks=ang(d[f'ref_{s}sh']-d[f'ref_{s}th'],d[f'ref_{s}ft']-d[f'ref_{s}sh'])[:L];i0=ev[s][0][0];q=(i0+np.arange(0,90,7))%L
        o+=f"\n   {s} src {' '.join(f'{x:3.0f}' for x in ks[q])}\n   {s} tgt {' '.join(f'{x:3.0f}' for x in k[q])}"
    return o
V=[json.loads(a) for a in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex:
    for v,r in zip(V,ex.map(lambda a:run(*a),enumerate(V))): print(v,r)
