"""strips of stick figures of a take, front and side. tr_stick.py out.png take:f0:f1[:K] ...  (blue = its right side)"""
import sys,os;sys.path.insert(0,'/home/claude/work/V2/estados/scr');sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
from es_path import path
def path_old(i):
    for p in('/home/claude/mocap/cmu/','/home/claude/work/TR/100style/','/home/claude/mocap/100style/'):
        if os.path.exists(p+i+'.bvh'): return p+i+'.bvh'
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
if __name__=='__main__':
    W,H=int(os.environ.get('W',110)),int(os.environ.get('H',170));jobs=[j.split(':') for j in sys.argv[2:]];K=max(int(j[3]) if len(j)>3 else 14 for j in jobs);im=Image.new('RGB',(W*K,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im);C={}
    for r,(i,f,g,*k) in enumerate(jobs):
        k=int(k[0]) if k else 14
        if i not in C: C[i]=Src(path(i),heading=np.array([0,-1,0.]))
        S=C[i];J=S.J;f=int(f);g=int(g) if int(g)>0 else S.n-2;hh=np.median(J['headend'][:,2])-0;sc=(H-26)/1.95;fl=np.percentile(np.minimum(J['Ltoe'][f:g,2],J['Rtoe'][f:g,2]),5)
        for c in range(k):
            q=int(f+(g-f)*c/max(1,k-1));lt=J['Lth'][q]-J['Rth'][q];a=np.arctan2(lt[1],lt[0]);cc,ss=np.cos(-a),np.sin(-a);Z=np.array([[cc,-ss,0],[ss,cc,0],[0,0,1]]);o=J['hips'][q]
            for v in(0,1):
                y0=H*(2*r+v+1)-8
                for p,n in B:
                    P=[Z@(J[x][q]-o)+[0,0,o[2]-fl] for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225)
                    xy=[(W*(c+.5)+p_[v]*sc,y0-p_[2]*sc) for p_ in P];D.line([c_ for q_ in xy for c_ in q_],fill=col,width=3)
                D.line([W*c+4,y0+2,W*(c+1)-4,y0+2],fill=(80,90,100));D.text((W*c+3,H*(2*r+v)+1),f'{q}' if c else f'{i} {q}',fill=(200,200,120))
    im.save(sys.argv[1])
