import json,os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RQ';f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
CW,CH,T=384,614,96;W,H=CW*3,CH+T;lab=[str(x) for x in np.load('/home/claude/work/seq.npz')['lab']];SR=dict(ss='CMU 104_19',c0702='CMU 07_02',id='CMU 82_08');O='/home/claude/work/VQ';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0
seg=json.load(open('/home/claude/work/seq.json'))['seg'];nm=[k for k,c in seg for _ in range(c)]
def go(k,v,fr,slow,vt):
    global n
    for q in fr:
        im=Image.new('RGB',(W,H),(14,18,22));D=ImageDraw.Draw(im);s='id' if k=='idq' else lab[q];t='Quieto' if k=='idq' else nm[q].capitalize()
        for i,w in enumerate('ABC'):
            p=Image.open(f'{R}/{k}_{v}_{w}/{q:05d}.png').convert('RGB');im.paste(p,(i*CW,T+(CH-p.height)//2));D.text((i*CW+14,56),(f'A  Captura real ({SR[s]})','B  Esqueleto de UMBRAL','C  Personaje renderizado')[i],fill=((240,200,120),(150,200,240),(240,240,240))[i],font=f(17))
        D.text((14,14),t+', '+vt,fill='white',font=f(25));D.text((W-14,14),'Cámara lenta, 1/2' if slow else 'Velocidad normal',fill=(255,190,60) if slow else 'white',font=f(25),anchor='ra')
        for x in(CW,CW*2): D.line([(x,T),(x,H)],fill=(14,18,22),width=4)
        im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
r=range
go('seq','side',r(0,1280,4),0,'perfil');go('seq','front',r(0,1280,4),0,'frente');go('seq','side',r(200,500,2),1,'perfil');go('seq','side',r(880,1120,2),1,'perfil');go('seq','back',r(180,500,4),0,'espalda');go('seq','back',r(760,1160,4),0,'espalda');go('seq','feet',r(220,420,2),1,'pies');go('seq','feet',r(900,1060,2),1,'pies');go('idq','front',r(0,764,4),0,'frente')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
