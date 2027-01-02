"""overview strips of takes: cd_stick.py out.png cols w take:f0:f1:step[:fref] ...   side view (facing right) above, front below"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
M=int(sys.argv[2]);W=int(sys.argv[3]);H=int(W*1.45);k0=W*.68;rows=[];ca={}
for j in sys.argv[4:]:
    i,a,b,st,*c=j.split(':');a,b,st=int(a),int(b),int(st)
    if i not in ca: ca[i]=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]))
    fr=list(range(a,min(b,ca[i].n-1),st));rows+=[(i,fr[q:q+M],int(c[0]) if c else None) for q in range(0,len(fr),M)]
im=Image.new('RGB',(W*M,H*2*len(rows)),(20,24,28));D=ImageDraw.Draw(im)
for r,(i,fr,rf) in enumerate(rows):
    J=ca[i].J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3))
    for k,g in enumerate(fr):
        l=(J['Lth']-J['Rth'])[rf if rf is not None else g];l=unit(l*[1,1,0]);fw=np.array([l[1],-l[0],0]);o=J['hips'][rf if rf is not None else g]*[1,1,0]+[0,0,fl]
        for v in(0,1):
            y0=H*(2*r+v+1)-8;D.line([W*k,y0,W*(k+1)-4,y0],fill=(80,90,100));ax=fw if v==0 else l
            for p,n in B:
                P=[J[x][g]-o for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225);D.line([c for q in P for c in (W*(k+.45)+(q@ax)*k0,y0-q[2]*k0)],fill=col,width=3)
        D.text((W*k+3,H*2*r+1),f'{i} {g}' if k==0 else str(g),fill=(255,255,255))
im.save(sys.argv[1]);print(im.size)
