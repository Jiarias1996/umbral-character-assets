import os,subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
sys.path.insert(0,'/home/claude/scripts')
from seqn import BL_,KL_
R='/home/claude/work/RCC/';S='/home/claude/work/seqc/';F={}
def f(z):
    if z not in F: F[z]=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z)
    return F[z]
CH,T=560,84;W,H=1152,CH+T;BG=(14,18,22);G_,WH=(170,175,180),(150,220,160);n=0
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf',os.environ.get('CRF','21'),'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
def out(im,rep=1):
    global n
    b=im.tobytes()
    for _ in range(rep): ff.stdin.write(b);n+=1
CA={}
def img(p,h):
    k=(p,h)
    if k not in CA:
        if len(CA)>60: CA.clear()
        x=Image.open(R+p).convert('RGB');CA[k]=x.resize((round(x.width*h/x.height),h),Image.LANCZOS)
    return CA[k]
def put(cells,title,sp='',rep=1,ws=None):
    """cells: (path,label); ws widths"""
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);ws=ws or [W//len(cells)]*len(cells);x0=0
    for (p,t),cw in zip(cells,ws):
        z=img(p,CH);
        if z.width>cw: a=(z.width-cw)//2;z=z.crop((a,0,a+cw,CH))
        im.paste(z,(x0+(cw-z.width)//2,T));D.text((x0+12,52),t,fill=WH,font=f(17));x0+=cw
        if x0<W: D.line([(x0,T-6),(x0,H)],fill=BG,width=4)
    D.text((12,12),title,fill='white',font=f(24))
    if sp: D.text((W-12,12),sp,fill='white' if 'normal' in sp else (255,190,60),font=f(24),anchor='ra')
    out(im,rep)
def card(a,b,sec=1.5):
    im=Image.new('RGB',(W,H),BG);D=ImageDraw.Draw(im);D.text((W/2,H/2-26),a,fill='white',font=f(40),anchor='mm');D.text((W/2,H/2+28),b,fill=G_,font=f(21),anchor='mm');out(im,int(sec*30))
L=lambda k:len(np.load(S+k+'.npz')['G'])
def e(p): return os.path.exists(R+p)
marks=[]
def chap(a,b): marks.append((round(n/30,1),a));card(a,b)
chap('Golpes afinados','a la izquierda los que te gustaron, a la derecha los de ahora; a la mitad de velocidad')
for k,t in BL_:
    m=max(L('v_'+k),L('n_'+k))
    for q in range(0,m,2): put([(f'v_{k}_side/{min(q,(L("v_"+k)-1)//2*2):05d}.png','Antes'),(f'n_{k}_side/{min(q,(L("n_"+k)-1)//2*2):05d}.png','Ahora')],t,'A la mitad')
l=[str(x) for x in np.load(S+'p_pelea.npz')['lab']]
for q in range(0,len(l),4): put([(f'p_pelea_q/{q:05d}.png','')],l[q],'Velocidad normal')
chap('Cuchillo','cada ataque a velocidad normal y después más lento')
for k,t in KL_:
    m=L('k_'+k)
    for q in range(0,m,4): put([(f'k_{k}_side/{q:05d}.png','De perfil'),(f'k_{k}_q/{q:05d}.png','Tres cuartos')],t,'Velocidad normal')
    for q in range(0,m,2): put([(f'k_{k}_side/{q//4*4:05d}.png','De perfil'),(f'k_{k}_q/{q:05d}.png','Tres cuartos')],t,'A la mitad')
l=[str(x) for x in np.load(S+'p_cuchillo.npz')['lab']]
for q in range(0,len(l),4): put([(f'p_cuchillo_q/{q:05d}.png','')],l[q],'Velocidad normal')
CUT=dict(c_desp=[(0,3000)],c_sad=[(0,1500),(2040,2640),(3120,4811)],c_rest=[(0,1680),(2640,4001)])
for k,a,b in(('c_desp','Cápsula: desesperada','un bucle de 25 segundos en el que ningún golpe se repite'),('c_sad','Cápsula: resignada','sentada, se para, da vueltas y vuelve a sentarse'),('c_rest','Cápsula: inquieta','camina, busca una salida, se sobresalta')):
    chap(a,b)
    for s0,s1 in CUT[k]:
        fr=list(range(s0,s1,4));fc=list(range(s0,s1,8))
        for q in fr: put([(f'{k}_cap/{q:05d}.png',''),(f'{k}_face/{min(s0+(q-s0)//8*8,fc[-1]):05d}.png','')],a,'Velocidad normal',ws=[576,576])
ff.stdin.close();ff.wait();print(n,round(n/30,1),'s',marks)
