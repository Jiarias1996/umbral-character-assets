import os,subprocess,sys,shutil,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R='/home/claude/work/RPK/';S='/home/claude/work/seqp/';f=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);CH,T=538,96;W,H=1152,CH+T+2;O='/home/claude/work/VPK';shutil.rmtree(O,ignore_errors=True);os.makedirs(O);n=0;BG=(14,18,22);G_,WH=(170,175,180),(150,220,160)
sys.path.insert(0,'/home/claude/scripts')
def put(cells,title,sp='Velocidad normal',rep=1):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);cw=W//len(cells)
    for i,(p,t) in enumerate(cells):
        x=Image.open(R+p).convert('RGB');r=CH/x.height;z=x.resize((round(x.width*r),CH),Image.LANCZOS);im.paste(z,(i*cw+(cw-z.width)//2,T));D.text((i*cw+14,56),t,fill=WH,font=f(18))
    for x in range(1,len(cells)): D.line([(x*cw,T-8),(x*cw,H)],fill=BG,width=4)
    D.text((14,14),title,fill='white',font=f(25));D.text((W-14,14),sp,fill='white' if 'normal' in sp else (255,190,60),font=f(25),anchor='ra')
    for _ in range(rep): im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
def card(a,b,sec=1.4):
    global n
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);D.text((W/2,H/2-26),a,fill='white',font=f(40),anchor='mm');D.text((W/2,H/2+28),b,fill=G_,font=f(22),anchor='mm')
    for _ in range(int(sec*30)): im.save(f'{O}/{n:05d}.jpg',quality=93);n+=1
L=lambda k:len(np.load(S+k+'.npz')['G']);NAM=dict(l.split('=') for l in ['Punch_Jab=Directo de izquierda','Punch_Cross=Directo de derecha','Punch_Hook=Gancho','Punch_Uppercut=De abajo hacia arriba','Punch_Combo=Tres seguidos','Punch_Desperate=Trompada desesperada','Kick_Front=Patada de frente','Kick_Round=Patada de costado','Kick_Low=Patada baja','Knee_Strike=Rodillazo','Kick_Shove=Para sacárselo de encima'])
card('Antes y ahora','los golpes con fórmulas contra los de captura real')
for q in range(0,L('o_old'),4): put([(f'o_old_side/{q:05d}.png','Antes: fórmulas'),(f'o_new_side/{q:05d}.png','Ahora: captura real')],'Directo, directo y patada')
card('Golpe por golpe','la persona real, ella de perfil y en tres cuartos; después, más lento')
for k,t in NAM.items():
    b='b_'+k;m=L(b);tr=[(f'{b}_side_A','Captura real'),(f'{b}_side','De perfil'),(f'{b}_q','Tres cuartos')]
    for q in range(0,m,4): put([(f'{d}/{q:05d}.png',x) for d,x in tr],t)
    for q in range(0,m,2): put([(f'{b}_side_A/{q//4*4:05d}.png','Captura real'),(f'{b}_side/{q:05d}.png','De perfil'),(f'{b}_q/{q//4*4:05d}.png','Tres cuartos')],t,'A la mitad')
card('Una pelea','se pone en guardia, encadena y la baja')
l=[str(x) for x in np.load(S+'p_pelea.npz')['lab']]
for q in range(0,len(l),4): put([(f'p_pelea_q/{q:05d}.png','')],l[q])
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],check=True);print(n,n/30)
