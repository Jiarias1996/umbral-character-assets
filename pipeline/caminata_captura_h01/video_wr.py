import json,os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RW';f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
CW,CH,T=384,614,96;W,H=CW*3,CH+T;SR=dict(c0702='CMU 07_02',r0907='CMU 09_07',j55='CMU 16_55',j57='CMU 16_57',id='CMU 82_08');O='/home/claude/work/VW';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0
lab={k:[str(x) for x in np.load(f'/home/claude/work/{k}.npz')['lab']] for k in('sa','sb')};nm={k:[a for a,c in json.load(open(f'/home/claude/work/{k}.json'))['seg'] for _ in range(c)] for k in('sa','sb')}
def go(k,v,fr,slow,vt):
    global n
    for q in fr:
        im=Image.new('RGB',(W,H),(14,18,22));D=ImageDraw.Draw(im)
        for i,w in enumerate('ABC'):
            p=Image.open(f'{R}/{k}_{v}_{w}/{q:05d}.png').convert('RGB');im.paste(p,(i*CW,T+(CH-p.height)//2));D.text((i*CW+14,56),(f'A  Captura real ({SR[lab[k][q]]})','B  Esqueleto de UMBRAL','C  Personaje renderizado')[i],fill=((240,200,120),(150,200,240),(240,240,240))[i],font=f(17))
        D.text((14,14),nm[k][q].capitalize()+', '+vt,fill='white',font=f(25));D.text((W-14,14),'Cámara lenta, 1/2' if slow else 'Velocidad normal',fill=(255,190,60) if slow else 'white',font=f(25),anchor='ra')
        for x in(CW,CW*2): D.line([(x,T),(x,H)],fill=(14,18,22),width=4)
        im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
r=range
go('sa','side',r(0,836,4),0,'perfil');go('sb','side',r(0,552,4),0,'perfil');go('sa','front',r(0,836,4),0,'frente');go('sb','front',r(0,552,4),0,'frente');go('sa','side',r(120,300,2),1,'perfil');go('sa','side',r(440,640,2),1,'perfil');go('sb','side',r(170,380,2),1,'perfil');go('sa','back',r(120,300,4),0,'espalda');go('sb','back',r(160,440,4),0,'espalda');go('sa','feet',r(130,280,2),1,'pies');go('sb','feet',r(180,370,2),1,'pies')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
