import json,os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RT';f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
CW,CH,T=384,614,96;W,H=CW*3,CH+T;SR=dict(c0702='CMU 07_02',id='CMU 82_08',t17='CMU 69_17',t19='CMU 69_19',w19='CMU 16_19',w17='CMU 16_17');O='/home/claude/work/VT';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0
lab={k:[str(x) for x in np.load(f'/home/claude/work/{k}.npz')['lab']] for k in('ta','tb')};nm={k:[a for a,c in json.load(open(f'/home/claude/work/{k}.json'))['seg'] for _ in range(c)] for k in('ta','tb')}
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
go('ta','front',r(0,532,4),0,'frente');go('ta','side',r(0,532,4),0,'perfil');go('tb','side',r(0,804,4),0,'perfil');go('tb','front',r(0,804,4),0,'frente');go('ta','front',r(60,200,2),1,'frente');go('ta','front',r(270,420,2),1,'frente');go('tb','side',r(130,330,2),1,'perfil');go('tb','side',r(420,600,2),1,'perfil');go('ta','back',r(40,440,4),0,'espalda');go('tb','back',r(120,640,4),0,'espalda');go('ta','feet',r(70,420,4),0,'pies');go('tb','feet',r(160,290,2),1,'pies');go('tb','feet',r(430,560,2),1,'pies')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
