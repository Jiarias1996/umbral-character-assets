"""stick film strips: an_tiras.py out.png take[:a-b] ...  (12 poses, view turned with the hips so it is always 3/4)"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);T=sys.argv[2:];N=12;W,H=104,128;im=Image.new('RGB',(70+N*W,len(T)*H),'white');D=ImageDraw.Draw(im)
L=[('hips','sp2','black'),('sp2','neck','black'),('neck','head','black')]
for s,c in(('L','#1565c0'),('R','#e65100')): L+=[('neck',s+'ua',c),(s+'ua',s+'fa',c),(s+'fa',s+'hand',c),('hips',s+'th',c),(s+'th',s+'sh',c),(s+'sh',s+'ft',c),(s+'ft',s+'toe',c)]
for r,t in enumerate(T):
    q,_,ab=t.partition(':');S=Src(f'/home/claude/mocap/cmu/{q}.bvh',heading=np.array([0,-1,0.]));J=S.J;a,b=(int(x) for x in ab.split('-')) if ab else (2,S.n-2);fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),5)
    D.text((4,r*H+6),q,fill='black',font=F);D.text((4,r*H+24),f'{(b-a)/120:.1f}s',fill='gray',font=F)
    lt=J['Lth']-J['Rth'];y0=np.arctan2(lt[a+4,1],lt[a+4,0])+np.radians(-40)
    for i,f in enumerate(np.linspace(a,b,N).astype(int)):
        o=J['hips'][f];P=lambda k:(70+i*W+W/2+((J[k][f]-o)[0]*np.cos(y0)+(J[k][f]-o)[1]*np.sin(y0))*62,r*H+H-12-(J[k][f][2]-fl)*62)
        D.line([(70+i*W+4,r*H+H-12),(70+i*W+W-4,r*H+H-12)],fill='#ccc')
        for u,v,c in L: D.line([P(u),P(v)],fill=c,width=3)
        h=P('head');D.ellipse([h[0]-6,h[1]-9,h[0]+6,h[1]+4],fill='gray')
im.save(sys.argv[1])
