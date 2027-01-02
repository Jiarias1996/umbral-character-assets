import sys;sys.path.insert(0,'/home/claude/scripts');import numpy as np;from ex_ras import *;from PIL import Image,ImageDraw
im=Image.new('RGB',(7*290,2*400))
for i in range(2,15):
    n=f'{i:02d}';d=np.load(f'/home/claude/work/H/{n}/fx/raw.npz');V=d['V']*1000;T=V[d['F']];k=(T[...,2].max(1)>1380)&(abs(T[...,0]).max(1)<150);T=T[k];im0=np.load(f'/home/claude/work/H/{n}/fx/im0.npy',mmap_mode='r');P=np.stack([T[...,1]+145,1710-T[...,2]],-1);a,_,_=raster(P,-T[...,0],np.concatenate([d['FU'][k],d['FN'][k]],2),290,330);c=samp(im0,a[...,:2]).astype(float)*np.clip(.4+.9*a[...,2:3],.3,1.3)*1.5
    q=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8));D=ImageDraw.Draw(q);[D.line([(0,1710-z),(290,1710-z)],fill=(0,200,200)) for z in range(1400,1701,50)];[D.line([(y+145,0),(y+145,330)],fill=(0,200,200)) for y in range(-100,151,50)];D.text((5,5),n,fill='yellow');im.paste(q,((i-2)%7*290,(i-2)//7*400))
im.save('/tmp/lm/side.png')
