"""sheet of stills straight from npz (A: capture, C: character). bk_sheet.py out.png view columns rowspec ...   rowspec = who:npz:prop[:f0-f1]"""
import sys,json,subprocess,os,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
out,view,K,*rows=sys.argv[1:];K=int(K);W,H=int(os.environ.get('W',168)),int(os.environ.get('H',269));T=f'/tmp/bk_s{os.getpid()}';R=[]
for i,r in enumerate(rows):
    w,k,p,*q=r.split(':');n=len(np.load(k)['G'])-1;a,b=map(int,q[0].split('-')) if q else (0,n);fr=[int(round(a+(b-a)*j/K)) for j in range(K)] if not q else [int(round(a+(b-a)*j/(K-1))) for j in range(K)];R.append((i,w,k,p,fr))
def go(x):
    i,w,k,p,fr=x;d=dict(np.load(k))
    n=len(d['G']);d.setdefault('slide',np.zeros(n))
    if 'obj' in d and d['obj'].ndim==0: d['obj']=np.array([str(d['obj']) if v else '' for v in d['objV']])
    if 'ref_travel' not in d and 'ref_TV' not in d: d['ref_travel']=0.
    k=f'{T}_{i}.npz';np.savez(k,**d)
    r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'base_2k.blend',os.path.abspath(k),f'{T}/{i}',json.dumps(dict(view=view,frames=sorted(set(fr)),w=W,h=H,samples=4,threads=1,prop=p))],cwd='/home/claude/work',capture_output=True,text=True)
    if r.returncode: print(x[:4],r.stderr[-500:])
with ThreadPoolExecutor(2) as e: list(e.map(go,R))
im=Image.new('RGB',(W*K,H*len(R)));D=ImageDraw.Draw(im)
for i,w,k,p,fr in R:
    for j,f in enumerate(fr): im.paste(Image.open(f'{T}/{i}/{f:05d}.png').convert('RGB'),(W*j,H*i));D.text((W*j+4,H*i+2),str(f),fill='white')
    D.text((30,H*i+2),os.path.basename(k)[:-4],fill='yellow')
im.save(out);shutil.rmtree(T)
