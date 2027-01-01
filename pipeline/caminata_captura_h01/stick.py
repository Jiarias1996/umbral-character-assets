"""stick figure sheet: python stick.py out.png file:f0:L ...  front row and side row, 8 phases"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw
B=[('hips','sp1'),('sp1','sp3'),('sp3','neck'),('neck','head'),('head','headend')]
for s in'LR': B+=[('hips',s+'th'),(s+'th',s+'sh'),(s+'sh',s+'ft'),(s+'ft',s+'toe'),(s+'toe',s+'toeend'),('sp3',s+'ua'),(s+'ua',s+'fa'),(s+'fa',s+'hand')]
W,H=150,200;jobs=sys.argv[2:];im=Image.new('RGB',(W*9,H*2*len(jobs)),(20,24,28));D=ImageDraw.Draw(im)
for r,j in enumerate(jobs):
    i,f,L=j.split(':');f,L=int(f),int(L);S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));J=S.J;q=slice(f,f+L)
    lat=(J['Lth']-J['Rth'])[q].mean(0);a=np.arctan2(lat[1],lat[0]);c,s_=np.cos(-a),np.sin(-a);Z=np.array([[c,-s_,0],[s_,c,0],[0,0,1]])
    fl=min(J['Ltoe'][q,2].min(),J['Rtoe'][q,2].min())
    for v in(0,1):
        D.text((6,H*(2*r+v)+6),f'{i} f{f}\nL{L} '+('frente' if v==0 else 'perfil'),fill=(255,255,255))
        for k in range(8):
            g=f+k*L//8;o=J['hips'][g]
            for p,n in B:
                P=[Z@(J[x][g]-o)+[0,0,o[2]-fl] for x in(p,n)];col=(110,170,240) if n[0]=='R' else (240,170,90) if n[0]=='L' else (225,225,225)
                if v==0: xy=[(W*(k+1.5)+p_[0]*95,H*(2*r+1)-12-p_[2]*95) for p_ in P]     # seen from the front: its left on our right
                else: xy=[(W*(k+1.5)+p_[1]*95,H*(2*r+2)-12-p_[2]*95) for p_ in P]
                D.line([c_ for q_ in xy for c_ in q_],fill=col,width=4)
            D.line([W*(k+1),H*(2*r+v+1)-10,W*(k+2)-6,H*(2*r+v+1)-10],fill=(80,90,100))
im.save(sys.argv[1])
