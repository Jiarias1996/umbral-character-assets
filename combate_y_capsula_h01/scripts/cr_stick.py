"""cr_stick.py out.png ncols h take:f0:f1[:ref] ... like fstick with size"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_over import *
M=int(sys.argv[2]);H=int(sys.argv[3]);jobs=sys.argv[4:];W=int(1840/M);im=Image.new('RGB',(W*M,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im);ca={};k_=min((H-14)/1.85,W/1.0)
for r,j in enumerate(jobs):
    i,a,b,*c=j.split(':');a,b=int(a),int(b);rf=int(c[0]) if c else a;top=float(c[1]) if len(c)>1 else 1.75;k_=min((H-14)/top,W/1.0)
    if i not in ca: ca[i]=Src(path(i),heading=np.array([0,-1,0.]))
    J=ca[i].J;fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3));l=(J['Lth']-J['Rth'])[rf];l=unit(l*[1,1,0]);fw=np.array([l[1],-l[0],0])
    for k,g in enumerate(np.linspace(a,b,M).astype(int)):
        o=J['hips'][g]*[1,1,0]+[0,0,fl]
        for v in(0,1):
            y0=H*(2*r+v+1)-6;D.line([W*k,y0,W*(k+1)-4,y0],fill=(80,90,100));ax=fw if v==0 else l
            for p,n in B:
                P=[J[x][g]-o for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225);D.line([c for q in P for c in (W*(k+(.33 if v==0 else .48))+(q@ax)*k_,y0-q[2]*k_)],fill=col,width=3)
        D.text((W*k+4,H*2*r+2),f'{i} {g}' if k==0 else str(g),fill=(255,255,255))
im.save(sys.argv[1])
