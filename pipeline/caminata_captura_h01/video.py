import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/work/R';O='/home/claude/work/V';os.makedirs(O,exist_ok=True);f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
W,H,T=1440,864,96;n=0;lab=('A  Captura real (CMU 07_02)','B  Esqueleto de UMBRAL','C  Personaje renderizado')
VN=dict(side='Perfil',front='Frente',back='Espalda',feet='Pies, perfil',upper='Torso y brazos')
def card(v,mode,fr):
    global n;im=Image.new('RGB',(W,H),(14,18,22));D=ImageDraw.Draw(im)
    for i,w in enumerate('ABC'):
        p=Image.open(f'{R}/{v}_{w}/{fr:05d}.png').convert('RGB')
        im.paste(p,(i*480,T+(768-p.height)//2));D.text((i*480+18,54),lab[i],fill=((240,200,120),(150,200,240),(240,240,240))[i],font=f(20))
    D.text((18,14),VN[v],fill='white',font=f(26));D.text((W-18,14),mode,fill=(255,190,60) if 'lenta' in mode else 'white',font=f(26),anchor='ra')
    for x in(480,960): D.line([(x,T),(x,H)],fill=(14,18,22),width=4)
    im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
for v in('front','side','back'):
    for fr in range(0,521,4): card(v,'Velocidad normal',fr)
    for fr in range(70,201): card(v,'Cámara lenta, 1/4',fr)
for v in('feet','upper'):
    if len(os.listdir(f'{R}/{v}_B' if os.path.exists(f'{R}/{v}_B') else '/var/empty' if os.path.exists('/var/empty') else '/tmp'))<71: continue
    for fr in range(64,206,2): card(v,'Cámara lenta, 1/2',fr)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print('frames',n,n/30)
