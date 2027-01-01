"""sheets of stills of a clip. gp_sheet.py out.png WxH cols view[,view] clip.npz[:f0-f1] ..."""
import sys,json,subprocess,os,shutil
import numpy as np
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
out,wh,K,views,*rows=sys.argv[1:];K=int(K);W,H=map(int,wh.split('x'));T=f'/tmp/gp_s{os.getpid()}';R=[]
for r in rows:
    k,*q=r.split(':');n=len(np.load(k)['G'])-1;a,b=map(int,q[0].split('-')) if q else(0,n);fr=[int(round(a+(b-a)*j/(K-1))) for j in range(K)]
    for v in views.split(','): R.append((len(R),k,v,fr))
def go(x):
    i,k,v,fr=x;d=dict(np.load(k));d.pop('obj',0);n=len(d['G']);d.setdefault('slide',np.zeros(n));d['ref_travel']=0.
    if 'cam' not in d:
        from scipy.ndimage import gaussian_filter1d as gf
        h=(d['H'][:,1]+d['H'][:,6]*1+d['H'][:,53]+d['H'][:,58])/4;d['cam']=np.c_[gf(h[:,:2],25,axis=0,mode='nearest'),np.zeros(n)]
    os.makedirs(T,exist_ok=True);z=f'{T}_{i}.npz';np.savez(z,**d)
    r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/fc_abc.py','C',os.environ.get('BL','/home/claude/work/FC/base_2k_cara.blend'),z,f'{T}/{i}',json.dumps(dict(view=v,frames=sorted(set(fr)),w=W,h=H,samples=4,threads=1,prop='none'))],cwd='/home/claude/work',capture_output=True,text=True);os.remove(z)
    if r.returncode: print(x[:3],r.stderr[-600:])
with ThreadPoolExecutor(2) as e: list(e.map(go,R))
C=int(os.environ.get('WRAP',K));ro=-(-K//C);im=Image.new('RGB',(W*C,H*ro*len(R)));D=ImageDraw.Draw(im)
for i,k,v,fr in R:
    for j,f in enumerate(fr): xy=(W*(j%C),H*(i*ro+j//C));im.paste(Image.open(f'{T}/{i}/{f:05d}.png').convert('RGB'),xy);D.text((xy[0]+4,xy[1]+2),f'{f}'+(f' {os.path.basename(k)[:-4]} {v}' if j==0 else ''),fill='yellow' if j==0 else 'white')
im.save(out);shutil.rmtree(T)
