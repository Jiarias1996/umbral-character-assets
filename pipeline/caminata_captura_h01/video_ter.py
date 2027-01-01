import os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RT3/';S='/home/claude/work/terr/';f=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);CH,T=614,96;W,H=1152,CH+T+2;O='/home/claude/work/VO3';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0;BG=(14,18,22);G_,WH=(170,175,180),(150,220,160)
lab=lambda k:[str(x) for x in np.load(S+k+'.npz')['lab']]
def put(cells,title,sp='Velocidad normal'):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);cw=W//len(cells)
    for i,(p,t) in enumerate(cells):
        x=Image.open(R+p).convert('RGB');x=x.crop((62,0,442,405)) if p[:3]=='c1_' else x;r=min(cw/x.width,CH/x.height);z=x.resize((cw,CH) if abs(x.width/x.height/(cw/CH)-1)<.05 else (round(x.width*r),round(x.height*r)),Image.LANCZOS);im.paste(z,(i*cw+(cw-z.width)//2,T+(CH-z.height)//2));D.text((i*cw+14,56),t,fill=WH,font=f(18))
    D.text((14,14),title,fill='white',font=f(25));D.text((W-14,14),sp,fill='white' if 'normal' in sp else (255,190,60),font=f(25),anchor='ra')
    for x in range(1,len(cells)): D.line([(x*cw,T),(x*cw,H)],fill=BG,width=4)
    im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def card(a,b,sec=1.3):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);D.text((W/2,H/2-26),a,fill='white',font=f(40),anchor='mm');D.text((W/2,H/2+28),b,fill=G_,font=f(22),anchor='mm')
    for _ in range(int(sec*30)): im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def two(k,a,ta,b,tb):
    l=lab(k)
    for q in range(0,len(l),4): put([(f'{k}_{a}/{q:05d}.png',ta),(f'{k}_{b}/{q:05d}.png',tb)],l[q])
card('La cara','parpadeo, mirada, miedo y dolor');two('c1','facef','De frente','faceq','Tres cuartos')
for q in range(0,260,4): put([(f'c2_face/{q:05d}.png','De cerca')],'Esfuerzo, caminando y apuntando')
card('Golpes, caídas y muertes','pasos y caídas de captura real; el golpe, a mano')
two('g1','side','De perfil','q','Tres cuartos')
for q in range(0,160,4): put([(f'a1_gunr/{q:05d}.png','Con pistola'),(f'a2_gunr/{q:05d}.png','Con escopeta'),(f'a2_side/{q:05d}.png','De perfil')],'Golpe mientras camina y apunta')
for k in('g2','g3','g4'): two(k,'side','De perfil','q','Tres cuartos')
card('Estados de terror','casi todo, de captura real')
two('t1','q','Cuerpo entero','face','De cerca');two('t2','side','De perfil','q','Tres cuartos');two('t3','side','De perfil','front','De frente');two('t4','side','De perfil','front','De frente')
for q in range(0,464,4): put([(f't5_side/{q:05d}.png','Caminar herida'),(f't6_side/{q:05d}.png','Correr rengueando'),(f't7_front/{q:05d}.png','Mirar alrededor')],'Herida y alerta')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
