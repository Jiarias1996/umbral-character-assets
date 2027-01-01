"""try leg settings: tryc.py cfg '{"k":v}' ...   knees, pelvis, foot accelerations vs the capture"""
import numpy as np,json,sys,subprocess;sys.path.insert(0,'/home/claude/scripts')
from src import ang
from concurrent.futures import ThreadPoolExecutor
nm=sys.argv[1];base=json.load(open(f'/home/claude/work/{nm}.json'));L=base['L']
def run(i,kw):
    c=json.loads(json.dumps(base));c['leg'].update(kw);json.dump(c,open(f'/tmp/q{i}.json','w'));r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/retarget.py',f'/tmp/q{i}.json',f'/tmp/q{i}.npz'],capture_output=True,text=True)
    if r.returncode: return r.stderr[-400:]
    d=np.load(f'/tmp/q{i}.npz');N=[str(x) for x in d['names']];H=d['H'];ev=json.loads(str(d['ev']));h=d['ref_hips'][:L];p=H[:L,N.index('Hips')];sc=float(d['travel'])/float(d['ref_travel'])
    A=lambda x:np.linalg.norm(np.roll(x,-1,0)+np.roll(x,1,0)-2*x,axis=-1)[2:-2].max()*14400
    o=f"v{float(d['travel'])/L*120:.2f} bob {np.ptp(p[:,2])*100:.1f}/{np.ptp(h[:,2])*100:.1f} corr {np.corrcoef(h[:,2],p[:,2])[0,1]:.3f} acel pelvis {A(p):.1f}/{A(h):.1f} IK "+str([l.split()[4][:5] for l in r.stdout.split('\n') if 'IK err' in l])+str(ev)
    for s,F in(('L','Left'),('R','Right')):
        k=ang(H[:,N.index(F+'LowerLeg')]-H[:,N.index(F+'UpperLeg')],H[:,N.index(F+'Foot')]-H[:,N.index(F+'LowerLeg')])[:L];ks=ang(d[f'ref_{s}sh']-d[f'ref_{s}th'],d[f'ref_{s}ft']-d[f'ref_{s}sh'])[:L];i0=ev[s][0][0];q=(i0+np.arange(-12,L-12,max(6,L//18)))%L
        ac=lambda x:np.abs(np.diff(x,2)).max()*14400;pk=lambda x:sorted(np.argsort(-np.abs(np.diff(x,2)))[:5].tolist())
        o+=f"\n   {s} src {' '.join(f'{x:3.0f}' for x in ks[q])} | acel {ac(ks):6.0f} tobillo {A(d[f'ref_{s}ft'][:L]):.0f}\n   {s} tgt {' '.join(f'{x:3.0f}' for x in k[q])} | acel {ac(k):6.0f} en {pk(k)} tobillo {A(H[:L,N.index(F+'Foot')]):.0f}"
    o+=f"\n   rodillas dif media {' '.join(str(round(float(np.abs(ang(H[:,N.index(F+'LowerLeg')]-H[:,N.index(F+'UpperLeg')],H[:,N.index(F+'Foot')]-H[:,N.index(F+'LowerLeg')])[:L]-ang(d[f'ref_{s}sh']-d[f'ref_{s}th'],d[f'ref_{s}ft']-d[f'ref_{s}sh'])[:L]).mean()),1)) for s,F in (('L','Left'),('R','Right')))}"
    g=json.loads(subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/ground.py',f'/tmp/q{i}.npz'],capture_output=True,text=True).stdout)
    o+='\n   pies '+' | '.join(f"{s} desliza max {v['max_slip_mm_per_frame_on_contact']:.1f} p95 {v['p95']:.1f} piso {v['min_z_mm']:.1f} {v['top'][:4]}" for s,v in g.items())
    return o
V=[json.loads(a) for a in sys.argv[2:]]
with ThreadPoolExecutor(4) as ex:
    for v,r in zip(V,ex.map(lambda a:run(*a),enumerate(V))): print(v,r)
