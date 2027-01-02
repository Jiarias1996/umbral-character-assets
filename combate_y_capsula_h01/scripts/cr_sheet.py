"""gp_sheet with crop: cr_sheet.py out cols views WxH x0,y0,x1,y1(fractions) clip[:a-b]..."""
import sys,subprocess,os
from PIL import Image
o,c,v,wh,cr,*cl=sys.argv[1:];W,H=map(int,wh.split('x'));x0,y0,x1,y1=map(float,cr.split(','));a=[]
for x in cl: k,*q=x.split(':');a.append(f'CR/cmp/{k}.npz'+(':'+q[0] if q else ''))
t=f'/tmp/cr_{os.getpid()}.png';subprocess.run([sys.executable,'-I','/home/claude/scripts/gp_sheet.py',t,wh,c,v,*a],cwd='/home/claude/work')
im=Image.open(t).convert('RGB');C=im.width//W;R=im.height//H;w,h=int((x1-x0)*W),int((y1-y0)*H);S=Image.new('RGB',(C*w,R*h))
for r in range(R):
    for k in range(C): S.paste(im.crop((int(k*W+x0*W),int(r*H+y0*H),int(k*W+x0*W)+w,int(r*H+y0*H)+h)),(k*w,r*h))
from PIL import ImageDraw
D=ImageDraw.Draw(S)
i=0
for x in cl:
    for u in v.split(','): D.text((3,i*h*(R//(len(cl)*len(v.split(',')))) +2),x+' '+u,fill='yellow');i+=1
S.save('/home/claude/work/CR/ver/'+o);print(S.size)
