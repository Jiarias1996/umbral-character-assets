import os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RP';f=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);CW,CH,T=384,614,96;W,H=CW*3,CH+T+2;O='/home/claude/work/VP';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0;BG=(14,18,22);Y,G_,WH=(240,200,120),(170,175,180),(150,220,160)
L={k:[str(x) for x in np.load(f'/home/claude/work/pols/{k}.npz')['lab']] for k in('wkb','rnb','sqb','twb','pr','sg')}
def put(cells,title,slow):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im)
    for i,(p,t,c) in enumerate(cells): im.paste(Image.open(R+'/'+p).convert('RGB').resize((CW,CH),Image.LANCZOS),(i*CW,T));D.text((i*CW+14,56),t,fill=c,font=f(18))
    D.text((14,14),title,fill='white',font=f(25));D.text((W-14,14),'Cámara lenta, 1/2' if slow else 'Velocidad normal',fill=(255,190,60) if slow else 'white',font=f(25),anchor='ra')
    for x in(CW,CW*2): D.line([(x,T),(x,H)],fill=BG,width=4)
    im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def ab(k,fr,slow):
    for q in fr: put([(f'{k}b_side_A/{q:05d}.png','Captura real',Y),(f'{k}a_side_C/{q:05d}.png','Antes',G_),(f'{k}b_side_C/{q:05d}.png','Ahora',WH)],L[k+'b'][q],slow)
def seq(k,v,o,nv,no,fr):
    for q in fr: put([(f'{k}a_{v}_C/{q:05d}.png','Antes, '+nv,G_),(f'{k}b_{v}_C/{q:05d}.png','Ahora, '+nv,WH),(f'{k}b_{o}_C/{q:05d}.png','Ahora, '+no,WH)],L[k+'b'][q],0)
def gun(k,t,fr,slow):
    for q in fr: put([(f'{k}_{v}_C/{q:05d}.png',s,WH) for v,s in(('gunr','Desde su derecha'),('gunl','Desde su izquierda'),('upper','De cerca'))],t+L[k][q].lower(),slow)
rg=range;nx=lambda k,t,s:[i for i,v in enumerate(L[k]) if v==t][::s]
for _ in(0,1): ab('wk',rg(0,260,4),0)
ab('wk',rg(0,261,2),1);ab('rn',rg(0,270,4),0);ab('rn',rg(0,90,2),1);ab('rn',rg(0,90,2),1)
seq('sq','side','front','de perfil','de frente',rg(0,len(L['sqb']),4));seq('tw','front','side','de frente','de perfil',rg(0,len(L['twb']),4))
gun('pr','Pistola: ',rg(0,120,4),0);gun('pr','Pistola: ',nx('pr','Recargar',2),1);gun('sg','Escopeta: ',rg(0,174,4),0);gun('sg','Escopeta: ',nx('sg','Cargar un cartucho',2),1)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
