import sys;sys.path.insert(0,'/home/claude/scripts')
from PIL import Image,ImageDraw
from src import *;from contacts import smooth
ids=[a.split(':') for a in sys.argv[2:]];W=150;H=215;N=12;im=Image.new('RGB',(W*N+70,2*H*len(ids)),'white');d=ImageDraw.Draw(im)
ch=[('hips','sp1','sp2','sp3','neck','neck1','head','headend')]+[tuple(s+k for k in('th','sh','ft','toe','toeend')) for s in 'LR']+[tuple(s+k for k in('ua','fa','hand')) for s in 'LR']+[('Lth','hips','Rth'),('Lua','sp3','Rua')]
for r,(i,f0,L) in enumerate(ids):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh');J=S.J
    for k in range(N):
        f=int(f0)+int(k*int(L)/N)
        for vi in(0,1):
            ox=70+W*k+W//2;oy=(2*r+vi+1)*H-12
            for c in ch:
                p=[(ox+(-(J[j][f]-J['hips'][f])[1] if vi==0 else (J[j][f]-J['hips'][f])[0])*108,oy-J[j][f][2]*108) for j in c]
                d.line(p,fill={'L':(200,30,30),'R':(20,70,200)}.get(c[0][0],(40,40,40)) if c[1] not in('hips','sp3') else (40,40,40),width=3)
    d.text((5,2*r*H+10),i,fill='black')
im.save(sys.argv[1])
