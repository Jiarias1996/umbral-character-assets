"""mu_video.py clip[,clip] out.mp4 [view]: the 14 side by side, real time, 30 fps"""
import sys,os,subprocess,numpy as np;from PIL import Image,ImageDraw
sys.path.insert(0,'/home/claude/work/V2/muertes/s');import mu_viz
O='/home/claude/work/V2/muertes/H/';cl=sys.argv[1].split(',');v=sys.argv[3] if len(sys.argv)>3 else 'q';S=(270,210);C=[]
for n in [f'{i:02d}' for i in range(1,15)]:
    c=next(c for c in cl if os.path.exists(f'{O}{n}/cmp/{c}.npz'));d=np.load(f'{O}{n}/cmp/{c}.npz');C.append((n,c,mu_viz.Skin(n,30000),d['G'].astype(float),d['H']))
m=max(len(c[3]) for c in C);p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{S[0]*7}x{S[1]*2}','-r','30','-i','-','-c:v','libx264','-crf','24','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
for f in range(0,m+30,4):
    im=Image.new('RGB',(S[0]*7,S[1]*2));dr=ImageDraw.Draw(im)
    for i,(n,c,sk,G,H) in enumerate(C):
        k=min(f,len(G)-1);ctr=H[0,1]*.5+H[-1,1]*.5;x,y=i%7*S[0],i//7*S[1];im.paste(Image.fromarray(mu_viz.img(sk,G[k],H[k],v,S,3.0,ctr,.72,tilt=18)),(x,y));dr.text((x+4,y+3),f'{n} {c}',fill=(0,0,0))
    p.stdin.write(np.asarray(im).tobytes())
p.stdin.close();p.wait();print(sys.argv[2])
