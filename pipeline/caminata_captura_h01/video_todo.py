import os,subprocess,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RO/';f=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);CH,T=614,96;W,H=1152,CH+T+2;O='/home/claude/work/VO';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0;BG=(14,18,22);Y,G_,WH,AM,GR=(240,200,120),(170,175,180),(150,220,160),(255,190,60),(120,225,140)
S='/home/claude/work/todos/';lab=lambda k:[str(x) for x in np.load(S+k+'.npz')['lab']]
def put(cells,title,speed='Velocidad normal',panel=None):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);k=len(cells)+(panel is not None);cw=W//k
    for i,(p,t,c) in enumerate(cells): x_=Image.open(R+p).convert('RGB');x_=x_.crop((60,60,420,444)) if p[:3] in('ca_','cb_') else x_;r_=min(cw/x_.width,CH/x_.height) if abs(x_.width/x_.height/(cw/CH)-1)>.04 else None;z_=x_.resize((cw,CH) if r_ is None else (round(x_.width*r_),round(x_.height*r_)),Image.LANCZOS);im.paste(z_,(i*cw+(cw-z_.width)//2,T+(CH-z_.height)//2));D.text((i*cw+14,56),t,fill=c,font=f(18))
    D.text((14,14),title,fill='white',font=f(25));D.text((W-14,14),speed,fill='white' if 'normal' in speed else AM,font=f(25),anchor='ra')
    if panel: panel(D,(k-1)*cw)
    for x in range(1,k): D.line([(x*cw,T),(x*cw,H)],fill=BG,width=4)
    im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def card(a,b,sec=1.4):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);D.text((W/2,H/2-26),a,fill='white',font=f(40),anchor='mm');D.text((W/2,H/2+28),b,fill=G_,font=f(22),anchor='mm')
    for _ in range(int(sec*30)): im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
CROP=(60,60,420,444)
def cara(k,tx,st,sp,rep=1):
    fr=sorted(int(x[:5]) for x in os.listdir(f'{R}ca_{k}'))
    for _ in range(rep):
        for q in fr: put([(f'ca_{k}/{q:05d}.png','Antes',G_),(f'cb_{k}/{q:05d}.png','Ahora',WH)],tx,sp)
card('La cara','antes se estiraba con cada giro del cuello');cara('Walk','Caminar',4,'Velocidad normal');cara('Turn_Right_180','Media vuelta',2,'Cámara lenta, 1/2');cara('Shotgun_Aim_Walk','Caminar apuntando',4,'Velocidad normal')
card('Retroceder','desde una captura real')
for _ in(0,1):
    for q in range(0,334,4): put([(f'bl_side_A/{q:05d}.png','Captura real',Y),(f'bl_side_C/{q:05d}.png','Sin arma',WH),(f'bp_side_C/{q:05d}.png','Apuntando',WH)],'Caminar hacia atrás')
l=lab('b0')
for q in range(0,len(l),4): put([(f'b0_side_C/{q:05d}.png','De perfil',WH),(f'b0_front_C/{q:05d}.png','De frente',WH)],l[q])
card('Disparar y recargar en movimiento','pistola y escopeta')
for k in('mb','ms','ml'):
    l=lab(k);t='Pistola: ' if k=='mb' else 'Escopeta: '
    for q in range(0,len(l),4): put([(f'{k}_side_C/{q:05d}.png','De perfil',WH),(f'{k}_gunr_C/{q:05d}.png','Desde su derecha',WH),(f'{k}_upper_C/{q:05d}.png','De cerca',WH)],t+l[q].lower())
card('Responder más rápido','la misma orden, en el mismo momento')
for k in('f1','f2','f3','f4'):
    a,b=lab(k+'a'),lab(k+'b');m=min(len(a),len(b));o=min([i for i,x in enumerate(a) if x!='x']);e=[next((i for i in range(o,len(x)) if x[i]=='o'),o) for x in(a,b)];tt=open(f'{S}{k}.txt').read();run=k=='f4';e=[o+338,o+106] if run else e;MX=2.9 if run else 2.2;WA,RE=('Arrancando ','Ya corre a los ') if run else ('Espera ','Responde a los ')
    def pan(q):
        def d(D,x):
            D.rectangle([x,T,W,H],fill=(24,30,36));c=x+192;on=q>=o
            D.text((c,T+80),'ORDEN' if on else 'Sin orden',fill=AM if on else G_,font=f(34),anchor='mm')
            for j,(nm,en) in enumerate((('Antes',e[0]),('Ahora',e[1]))):
                y=T+190+j*170;D.text((x+30,y),nm,fill='white',font=f(22));w_=(min(q,en)-o)/120 if on else 0;D.rectangle([x+30,y+40,W-30,y+64],outline=(70,80,90),width=2);D.rectangle([x+30,y+40,x+30+max(0,w_)/MX*(W-60-x),y+64],fill=AM)
                D.text((x+30,y+78),(WA+f'{max(0,w_):.1f}'.replace('.',',')+' s') if q<en or not on else (RE+f'{(en-o)/120:.1f}'.replace('.',',')+' s' if en>o else 'Responde enseguida'),fill=AM if q<en and on else G_ if not on else GR,font=f(20))
        return d
    for q in range(0,m,4): put([(f'{k}a/{q:05d}.png','Antes',G_),(f'{k}b/{q:05d}.png','Ahora',WH)],tt,panel=pan(q))
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
