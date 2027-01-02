"""puts the tiles of the 14 together: h_video_junta.py out.mp4"""
import sys,os,subprocess,shutil
from PIL import Image,ImageDraw,ImageFont
V='/home/claude/work/H/vid/';O='/home/claude/work/H/vid_cuadros';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);ft=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);W,Ht,T=1280,720,56;BG=(14,18,22);N=[f'{i:02d}' for i in range(1,15)];k=0
WHO=['la original','enérgico','nerviosa','fuerte, cansada','pesado, lento','seguro','precisa','tranquilo','apesadumbrada','militar','relajado','viejo','tenso','decidida']
def card(a,b,sec=1.6):
    global k
    im=Image.new('RGB',(W,Ht),BG);D=ImageDraw.Draw(im);D.text((W/2,Ht/2-26),a,fill='white',font=ft(40),anchor='mm');D.text((W/2,Ht/2+30),b,fill=(170,175,180),font=ft(22),anchor='mm')
    for _ in range(int(sec*30)): im.save(f'{O}/{k:05d}.jpg',quality=93);k+=1
def seg(i,title,sub=''):
    global k
    n=min(len(os.listdir(V+i+'/'+h)) for h in N)
    for q in range(n):
        im=Image.new('RGB',(W,Ht),BG);D=ImageDraw.Draw(im);D.text((14,14),title,fill='white',font=ft(24));D.text((W-14,18),sub,fill=(170,175,180),font=ft(18),anchor='ra')
        for j,h in enumerate(N):
            a=Image.open(f'{V}{i}/{h}/{q:04d}.jpg');c=7 if a.width<200 else 5;w,hh=(182,330) if c==7 else (255,216);x,y=(j%c)*(w+1),T+(j//c)*(hh+2)
            if c==5 and j>=10: x+=w//2
            im.paste(a if a.size==(w,hh) else a.crop((0,0,w,hh)),(x,y));D.rectangle([x,y,x+w-1,y+19],fill=(14,18,22));D.text((x+5,y+2),h+('  '+WHO[j] if c==7 or True else ''),fill=(150,220,160),font=ft(12))
        im.save(f'{O}/{k:05d}.jpg',quality=93);k+=1
card('Los 14 humanos','los mismos movimientos, cada uno a su manera')
seg('a1','Caminar','cada uno a su velocidad');seg('a2','Caminar, de perfil');seg('a3','Correr');seg('a4','Quietos');seg('b1','Heridos');seg('b2','Apuntar con pistola y caminar');seg('b3','Disparar y bombear la escopeta');seg('c1','Tres puños y una patada');seg('c2','Caer y levantarse');seg('c3','Miedo','las caras, de cerca')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(k,k/30)
