"""strips of strikes on the original skeleton seen from the side (facing right) and the front: fstick.py out.png frames take:f0:f1[:fref] ..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
M=int(sys.argv[2]);W,H=128,178;jobs=sys.argv[3:];im=Image.new('RGB',(W*M,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im);ca={}
for r,j in enumerate(jobs):
    i,a,b,*c=j.split(':');a,b=int(a),int(b);rf=int(c[0]) if c else a
    if i not in ca: ca[i]=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]))
    J=ca[i].J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));l=(J['Lth']-J['Rth'])[rf];l=unit(l*[1,1,0]);fw=np.array([l[1],-l[0],0]);o=J['hips'][rf]*[1,1,0]+[0,0,fl]
    for k,g in enumerate(np.linspace(a,b,M).astype(int)):
        for v in(0,1):
            y0=H*(2*r+v+1)-12;D.line([W*k,y0,W*(k+1)-4,y0],fill=(80,90,100));ax=fw if v==0 else l
            for p,n in B:
                P=[J[x][g]-o for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225);D.line([c for q in P for c in (W*(k+.45)+(q@ax)*88,y0-q[2]*88)],fill=col,width=4)
        D.text((W*k+4,H*2*r+2),f'{i} {g}' if k==0 else str(g),fill=(255,255,255))
im.save(sys.argv[1])
