"""overview of takes as stick figures on a centred pelvis: cr_over.py out.png ncols take[:f0:f1] ...   (top side view, bottom front view, re-centred each frame, height kept)"""
import sys,os;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
def path(i):
    for d in('/home/claude/work/CR/src/','/home/claude/mocap/cmu/'):
        if os.path.exists(d+i+'.bvh'): return d+i+'.bvh'
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
if __name__=='__main__':
    M=int(sys.argv[2]);W,H=92,112;jobs=sys.argv[3:];im=Image.new('RGB',(W*M,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im);k_=54
    for r,j in enumerate(jobs):
        i,*q=j.split(':');S=Src(path(i),heading=np.array([0,-1,0.]));J=S.J;a,b=(int(q[0]),min(int(q[1]),S.n-1)) if q else(0,S.n-1);fl=min(np.percentile(J['Ltoe'][:,2],3),np.percentile(J['Rtoe'][:,2],3))
        for k,g in enumerate(np.linspace(a,b,M).astype(int)):
            l=(J['Lth']-J['Rth'])[g];l=unit(l*[1,1,0]);fw=np.array([l[1],-l[0],0]);o=J['hips'][g]*[1,1,0]+[0,0,fl]
            for v in(0,1):
                y0=H*(2*r+v+1)-6;D.line([W*k,y0,W*(k+1)-4,y0],fill=(80,90,100));ax=fw if v==0 else l
                for p,n in B:
                    P=[J[x][g]-o for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225);D.line([c for z in P for c in (W*(k+.45)+(z@ax)*k_,y0-z[2]*k_)],fill=col,width=3)
            D.text((W*k+3,H*2*r+1),f'{i} {g}' if k==0 else str(g),fill=(255,255,255))
        print(i,S.n,round(S.fps),'fps')
    im.save(sys.argv[1])
