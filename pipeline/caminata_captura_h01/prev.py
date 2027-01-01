"""quick look: prev.py out.png cfg...  (A over C, front and side, 6 phases)"""
import json,subprocess,sys,shutil,os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ks=sys.argv[2:];W,H=int(os.environ.get("W",210)),int(os.environ.get("H",336));jobs=[]
for k in ks:
    L=json.load(open(k+'.json'))['L'];fr=[round(i*L/6) for i in range(6)]
    for v in('front','side'):
        for w in'AC': d=f'pv/{k}_{v}_{w}';shutil.rmtree(d,ignore_errors=True);jobs.append((k,v,w,d,fr))
def go(j):
    k,v,w,d,fr=j;r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',d,json.dumps(dict(view=v,frames=fr,w=W,h=H,samples=5))],capture_output=True,text=True)
    if r.returncode: print(j[:3],r.stderr[-400:])
with ThreadPoolExecutor(2) as e: list(e.map(go,jobs))
im=Image.new('RGB',(W*12,H*2*len(ks)))
for k,v,w,d,fr in jobs:
    for c,f in enumerate(fr): im.paste(Image.open(f'{d}/{f:05d}.png').convert('RGB'),(W*(c+6*(v=='side')),H*(2*ks.index(k)+(w=='C'))))
im.save(sys.argv[1])
