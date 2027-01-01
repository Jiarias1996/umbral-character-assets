"""small stills of one clip (two views) for looking at it. rs_still.py clip.npz out.png frames view[,view] [prop]"""
import sys,os,json,subprocess,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from PIL import Image,ImageDraw
f,out,fr,vs=sys.argv[1:5];prop=sys.argv[5] if len(sys.argv)>5 else 'none';d=dict(np.load(f));N=[str(x) for x in d['names']];n=len(d['G']);r=d['H'][0,0]*[1,1,0];H=d['H']-r;hp=H[:,N.index('Hips'),:2]
fr=[int(x) for x in fr.split(',')] if ',' in fr else np.linspace(0,n-1,int(fr)).round().astype(int).tolist();t=f'/tmp/rs_st{os.getpid()}'
np.savez(t+'.npz',names=d['names'],G=d['G'],H=H,slide=np.zeros(n),fps=120.,travel=0.,TV=np.array([0,-1e-9,0]),ref_TV=np.array([0,-1e-9,0]),ref_travel=0.,cam=np.c_[gf(hp,16,axis=0,mode='nearest'),np.zeros(n)],lab=np.array(['']*n));w,h=(230,368);vs=vs.split(',');im=Image.new('RGB',(w*len(fr),h*len(vs)))
ps=[subprocess.Popen(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py','C','/home/claude/work/base_2k.blend',t+'.npz',f'{t}_{v}',json.dumps(dict(view=v,frames=fr,w=w,h=h,samples=3,threads=1,prop=prop))],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for v in vs]
for p in ps:
    o=p.communicate()[0]
    if p.returncode: print(o[-600:])
for j,v in enumerate(vs):
    for i,x in enumerate(fr): im.paste(Image.open(f'{t}_{v}/{x:05d}.png').convert('RGB'),(i*w,j*h));ImageDraw.Draw(im).text((i*w+4,j*h+4),str(x),fill='white')
im.save(out)
