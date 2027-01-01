"""orthographic front / side / top views of the rest mesh (vertex scatter) with bones drawn: args rig.blend out.png [region]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image,ImageDraw
blend,out=sys.argv[-3],sys.argv[-2];reg=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];m=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];co=verts_np(m);B=ob.data.bones
boxes={'full':((-0.8,0.8),(-0.3,0.3),(0,1.75)),'arm':((0.0,0.75),(-0.2,0.2),(1.15,1.55)),'leg':((-0.3,0.3),(-0.25,0.25),(0,1.0))}
(x0,x1),(y0,y1),(z0,z1)=boxes[reg];S=900
views=[('frente (X-Z)',0,2,False),('arriba (X-Y)',0,1,True),('lado (Y-Z)',1,2,False)]
ims=[]
for title,a,b,flip in views:
    ra=[(x0,x1),(y0,y1),(z0,z1)][a];rb=[(x0,x1),(y0,y1),(z0,z1)][b];sc=S/max(ra[1]-ra[0],rb[1]-rb[0])
    w=int((ra[1]-ra[0])*sc)+20;h=int((rb[1]-rb[0])*sc)+40;im=Image.new('RGB',(w,h),(250,250,250));D=ImageDraw.Draw(im)
    def P(p): u=(p[a]-ra[0])*sc+10;v=(rb[1]-p[b])*sc+30 if not flip else (p[b]-rb[0])*sc+30;return (u,v)
    sel=(co[:,0]>=x0)&(co[:,0]<=x1)&(co[:,1]>=y0)&(co[:,1]<=y1)&(co[:,2]>=z0)&(co[:,2]<=z1)
    for p in co[sel][::1]:
        u,v=P(p);D.point((u,v),fill=(150,150,170))
    for bn in B:
        if not bn.use_deform and bn.name!='Root': continue
        h_=np.array(bn.head_local);t_=np.array(bn.tail_local)
        if not (sel.any()): continue
        col=(220,30,30) if 'Left' in bn.name else ((30,60,220) if 'Right' in bn.name else (20,140,20))
        if 'Helper' in bn.name or 'Twist' in bn.name: col=(230,150,0)
        D.line([P(h_),P(t_)],fill=col,width=3);u,v=P(h_);D.ellipse((u-4,v-4,u+4,v+4),outline=(0,0,0),width=2)
    D.text((10,8),title,fill=(0,0,0));ims.append(im)
W=sum(i.size[0] for i in ims)+20;Hh=max(i.size[1] for i in ims);C=Image.new('RGB',(W,Hh),(255,255,255));x=0
for i in ims: C.paste(i,(x,0));x+=i.size[0]+10
C.save(out);print('OK',out)
