"""side strip of a take on its original skeleton: stick3.py out.png take:f0:f1 ... (12 poses per row, profile above, front below)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
W,H,M=140,190,14;jobs=sys.argv[2:];im=Image.new('RGB',(W*M,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im)
for r,j in enumerate(jobs):
    i,a,b=j.split(':');S=Src(f'/home/claude/mocap/cmu/{i}.bvh');J=S.J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3))
    for k,g in enumerate(np.linspace(int(a),int(b),M).astype(int)):
        o=J['hips'][g]
        for v in(0,1):
            y0=H*(2*r+v+1)-12;D.line([W*k,y0,W*(k+1)-6,y0],fill=(80,90,100))
            for p,n in B:
                P=[J[x][g]-o+[0,0,o[2]-fl] for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225);D.line([c for q in P for c in (W*(k+.5)+(q[1] if v==0 else q[0])*90,y0-q[2]*90)],fill=col,width=4)
        D.text((W*k+4,H*2*r+4),f'{i} {g}',fill=(255,255,255))
im.save(sys.argv[1])
