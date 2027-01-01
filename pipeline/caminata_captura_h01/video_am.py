import json,os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RA';f=lambda z,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',z)
CW,CH,T=384,614,96;W,H=CW*3,CH+T+2;O='/home/claude/work/VA';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0;BG=(14,18,22)
L={k:[str(x) for x in np.load(f'/home/claude/work/arms/{k}.npz')['lab']] for k in['wa1','wa2','wb','wp','ws']+[f'c{i}' for i in range(1,10)]}
Y,BL,WH=(240,200,120),(150,200,240),(240,240,240)
def put(cells,title,slow):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im)
    for i,(p,t,c) in enumerate(cells): im.paste(Image.open(p).convert('RGB').resize((CW,CH),Image.LANCZOS),(i*CW,T));D.text((i*CW+14,56),t,fill=c,font=f(17))
    D.text((14,14),title,fill='white',font=f(25));D.text((W-14,14),'Cámara lenta, 1/2' if slow else 'Velocidad normal',fill=(255,190,60) if slow else 'white',font=f(25),anchor='ra')
    for x in(CW,CW*2): D.line([(x,T),(x,H)],fill=BG,width=4)
    im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def abc(k,v,fr,slow,ref):
    for q in fr: put([(f'{R}/{k}_{v}_{w}/{q:05d}.png',(f'A  Persona armada real ({ref})','B  Esqueleto de UMBRAL','C  Personaje renderizado')[i],(Y,BL,WH)[i]) for i,w in enumerate('ABC')],'Escopeta: '+L[k][q].lower(),slow)
def views(k,vs,names,fr,slow,pre): 
    for q in fr: put([(f'{R}/{k}_{v}_C/{q:05d}.png',t,WH) for v,t in zip(vs,names)],pre+L[k][q].lower(),slow)
nm={'Strafe_Left':'De costado, izquierda','Strafe_Right':'De costado, derecha','Stealth':'Sigilo','Run':'Correr'}
def trio(ks,title):
    def t(k): a=L[k][0].split('_',2);return ('Pistola: ' if a[0]=='Pistol' else 'Escopeta: ')+nm[a[2]].lower()
    m=min(min(len(L[k]),270) for k in ks)
    for q in range(0,m,4): put([(f'{R}/{k}_q_C/{q:05d}.png',t(k),WH) for k in ks],title,0)
def rng(k,t,s): x=[i for i,v in enumerate(L[k]) if v==t];return range(x[0],x[-1]+1,s)
V=('front','side','back');VN=('Cámara de frente','Cámara de perfil','Cámara de atrás')
abc('wa1','side',range(0,len(L['wa1']),4),0,'100STYLE');abc('wa2','side',range(0,len(L['wa2']),4),0,'100STYLE');abc('wb','gunr',range(0,len(L['wb']),2),1,'CMU 79_96')
views('wp',V,VN,range(0,len(L['wp']),4),0,'Pistola: ');views('wp',('gunr','gunl','upper'),('Desde su derecha','Desde su izquierda','De cerca'),rng('wp','Recargar',2),1,'Pistola: ')
views('ws',V,VN,range(0,len(L['ws']),4),0,'Escopeta: ')
trio(('c1','c2','c3'),'Apuntando con pistola');trio(('c4','c5','c6'),'Apuntando con escopeta');trio(('c7','c8','c9'),'Con el arma baja')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
