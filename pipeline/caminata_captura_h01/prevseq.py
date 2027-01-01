import json,subprocess,sys,shutil
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
fr=[int(x) for x in sys.argv[2].split(',')];vs=sys.argv[3].split(',');who=sys.argv[4];W,H=240,384;jobs=[(v,w) for v in vs for w in who]
def go(j):
    v,w=j;shutil.rmtree(f'pv/q_{v}_{w}',ignore_errors=True);r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'seq_120.blend','seq.npz',f'pv/q_{v}_{w}',json.dumps(dict(view=v,frames=fr,w=W,h=H,samples=5))],capture_output=True,text=True)
    if r.returncode: print(r.stderr[-500:])
with ThreadPoolExecutor(3) as e: list(e.map(go,jobs))
im=Image.new('RGB',(W*len(fr),H*len(jobs)))
for r,(v,w) in enumerate(jobs):
    for c,f in enumerate(fr): im.paste(Image.open(f'pv/q_{v}_{w}/{f:05d}.png').convert('RGB'),(c*W,r*H))
im.save(sys.argv[1])
