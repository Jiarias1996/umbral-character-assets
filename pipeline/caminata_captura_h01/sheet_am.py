"""sheet of armed poses from the rendered frames. sheet_am.py out.png"""
import sys;from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RA';F=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);L=lambda k:[str(x) for x in np.load(f'/home/claude/work/arms/{k}.npz')['lab']]
def at(k,t,u,s=4,nth=0): x=[i for i,v in enumerate(L(k)) if v==t];i=int(x[0]+u*(x[-1]-x[0]));return i//s*s
rows=[('Pistola',[('wp','front',at('wp',t,u),n) for t,u,n in(('Levantar',.35,'Levantar'),('Disparar',.06,'Disparar'),('Caminar apuntando',.3,'Caminar apuntando'),('Girar 90° apuntando',.5,'Girar 90°'),('Frenar apuntando',.8,'Frenar'))]+[('wp','upper',at('wp','Recargar',u,2),'Recargar') for u in(.27,.5)]),
 ('Escopeta',[('ws','side',at('ws',t,u),n) for t,u,n in(('Arrancar',.7,'Caminar'),('Correr',.3,'Correr'),('Frenar la carrera',.4,'Frenar'))]+[('wb','gunr',at('wb',t,u,2),n) for t,u,n in(('Levantar la escopeta',.55,'Levantar'),('Disparar',.2,'Disparar'),('Bombear',.5,'Bombear'))]+[('ws','front',at('ws','Arrancar',.2),'Arma baja')]),
 ('De costado y sigilo',[(k,'q',q,n) for k,q,n in(('c1',60,'Izquierda'),('c2',60,'Derecha'),('c3',100,'Sigilo apuntando'),('c4',60,'Izquierda'),('c5',60,'Derecha'),('c6',100,'Sigilo apuntando'),('c9',100,'Sigilo, arma baja'))])]
w,h=250,400;im=Image.new('RGB',(w*7,(h+70)*3),(14,18,22));D=ImageDraw.Draw(im)
for j,(t,c) in enumerate(rows):
    D.text((10,j*(h+70)+8),t,fill='white',font=F(22))
    for i,(k,v,q,n) in enumerate(c): x=i*w;y=j*(h+70)+66;im.paste(Image.open(f'{R}/{k}_{v}_C/{q:05d}.png').convert('RGB').resize((w-4,h),Image.LANCZOS),(x+2,y));D.text((x+10,y-26),n,fill=(150,200,240),font=F(16))
im.save(sys.argv[1])
