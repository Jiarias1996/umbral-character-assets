import json,os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/work/RL';f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
CW,CH,T=416,666,96;W,H=CW*3,CH+T;SRC=dict(sl='CMU 69_59',sr='CMU 69_62',k136='CMU 136_09');LN=dict(sl=122,sr=122,k136=144)
def make(name,seq,title):
    O=f'/home/claude/work/VL_{name}';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0
    for k,v,slow,cyc,rep in seq:
        L=LN[k];fr=list(range(0,L*cyc+1,2 if slow else 4))*rep;lab=(f'A  Captura real ({SRC[k]})','B  Esqueleto de UMBRAL','C  Personaje renderizado')
        for q in fr:
            im=Image.new('RGB',(W,H),(14,18,22));D=ImageDraw.Draw(im)
            for i,w in enumerate('ABC'):
                p=Image.open(f'{R}/{k}_{v}_{w}/{q:05d}.png').convert('RGB');im.paste(p,(i*CW,T+(CH-p.height)//2));D.text((i*CW+14,56),lab[i],fill=((240,200,120),(150,200,240),(240,240,240))[i],font=f(18))
            D.text((14,14),title[k]+', '+dict(front='frente',side='perfil',back='espalda',feet='pies')[v],fill='white',font=f(25));D.text((W-14,14),'Cámara lenta, 1/2' if slow else 'Velocidad normal',fill=(255,190,60) if slow else 'white',font=f(25),anchor='ra')
            for x in(CW,CW*2): D.line([(x,T),(x,H)],fill=(14,18,22),width=4)
            im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
    out=f'{sys.argv[1]}/humano01_{name}_ABC.mp4';subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True);print(out,n,n/30)
lat=[x for k in('sl','sr') for x in((k,'front',0,3,1),(k,'front',1,1,2),(k,'back',0,2,1),(k,'side',0,2,1),(k,'feet',1,1,2))]
make('laterales',lat,dict(sl='Lateral izquierdo',sr='Lateral derecho'))
make('sigilo',[('k136','front',0,3,1),('k136','front',1,1,1),('k136','side',0,3,1),('k136','side',1,1,2),('k136','back',0,2,1),('k136','feet',1,1,2)],dict(k136='Sigilo'))
