"""contact sheets: capture (sticks, front and side) over the character, front and side.  tr_sheet.py out.jpg quietos|andando"""
import sys,os,json,subprocess,shutil;out,which=sys.argv[1:3];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts')
from tr_stick import *;from PIL import ImageFont;from concurrent.futures import ThreadPoolExecutor;from scipy.ndimage import gaussian_filter1d as gf
C='/home/claude/work/TR/cmp/';T=f'/tmp/tr_s{os.getpid()}';W,H=int(os.environ.get('W',150)),int(os.environ.get('H',240));K=8;n=lambda k:len(np.load(C+k+'.npz')['G'])-1
raw=np.load('/home/claude/work/TR/st/Idle_Alert_B.npz')['raw'];ri=np.load('/home/claude/work/TR/st/Injured_Idle.npz')['raw']
A=[('Idle_Alert_Enter',None,None,'se pone alerta (mezcla a mano)'),('Idle_Alert','140_06',lambda f:raw[0]+f,'alerta quieta (bucle)'),('Idle_Alert_Exit',None,None,'afloja (mezcla a mano)'),('Idle_Look_Around','77_04',lambda f:4+f,'mira alrededor'),('Scared_Enter','79_73',lambda f:36+f,'se asusta'),('Scared_Idle','79_73',lambda f:300+f,'asustada, se abraza (bucle)'),('Scared_Exit','79_73',lambda f:575+f,'se le pasa'),('Injured_Enter',None,None,'se agarra la herida (mezcla a mano)'),('Injured_Idle','91_26',lambda f:ri[0]+f,'herida quieta (bucle)'),('Injured_Exit',None,None,'se suelta (mezcla a mano)'),('Cower_Enter','77_09',lambda f:588+f*102/n('Cower_Enter'),'se agacha y se cubre'),('Cower_Idle','77_09',lambda f:690+f*.5,'encogida, espía (bucle, mitad de velocidad)'),('Cower_Exit','77_09',lambda f:782+f*147/n('Cower_Exit'),'se levanta'),('CAPAS',None,None,'miradas sobre el quieto y respiración agitada')]
B=[('Scared_Walk','142_17',lambda f:1123+(52+f)%548,'camina con miedo (bucle)'),('Scared_Walk_Start','142_17',lambda f:1123+(52+f-n('Scared_Walk_Start'))%548,'arranca'),('Scared_Walk_Stop','142_17',lambda f:1175+f,'frena'),('Injured_Walk','91_26',lambda f:555+f,'camina herida (bucle)'),('Injured_Walk_Start','91_26',lambda f:867-n('Injured_Walk_Start')+f,'arranca'),('Injured_Walk_Stop','91_26',lambda f:555+f,'frena'),('Limp_Run','LimpRight_FR',lambda f:493+((40+f)%188)/2,'corre rengueando (bucle)'),('Limp_Run_Start','LimpRight_FR',lambda f:493+((40+f-n('Limp_Run_Start'))%188)/2,'arranca'),('Limp_Run_Stop','LimpRight_FR',lambda f:493+((40+f)%188)/2,'frena'),('Scared_Run','Followed_FR',lambda f:600+((f-43)%180)*84/180,'corre asustada, mira atrás (bucle; piernas de Run)'),('Scared_Run_Start','Followed_FR',lambda f:600+((f-105-43)%180)*84/180,'arranca'),('Scared_Run_Stop','Followed_FR',lambda f:600+((f-43)%180)*84/180,'frena')]
JB=A if which=='quietos' else B;SRC={}
def sticks(D,x0,y0,i,q,v,w,h,lab):
    if i not in SRC: SRC[i]=Src(path(i),heading=np.array([0,-1,0.]));J=SRC[i].J;SRC[i].fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),8)
    S=SRC[i];J=S.J;q=int(round(min(q,S.n-2)));sc=(h-24)/1.9;lt=J['Lth'][q]-J['Rth'][q];a=np.arctan2(lt[1],lt[0]);cc,ss=np.cos(-a),np.sin(-a);Z=np.array([[cc,-ss,0],[ss,cc,0],[0,0,1]]);o=J['hips'][q]
    for p,m in B_:
        col=(110,170,240) if m[0]=='R' else (240,170,90) if m[0]=='L' else (225,225,225);P=[Z@(J[x][q]-o)+[0,0,o[2]-S.fl] for x in(p,m)];xy=[(x0+w/2+p_[v]*sc,y0+h-8-p_[2]*sc) for p_ in P];D.line([c for r in xy for c in r],fill=col,width=3)
    D.text((x0+3,y0+h-14),lab+str(q),fill=(150,150,110))
import tr_stick;B_=tr_stick.B;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15);f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
jobs=[];fr={}
for k,i,m,t in JB:
    if k=='CAPAS':
        I_='/home/claude/work/N/cmp/Idle.npz';L_='/home/claude/work/TR/capas/';P='/home/claude/bpyenv/bin/python';G=[];H_=[]
        for z in('Look_Left','Look_Right','Look_Up','Look_Down'): subprocess.run([P,'/home/claude/scripts/tr_over.py',I_,L_+z+'.npz',T+'x.npz']);d=np.load(T+'x.npz');G.append(d['G'][0]);H_.append(d['H'][0])
        subprocess.run([P,'/home/claude/scripts/tr_over.py',I_,L_+'Breath_Heavy.npz',T+'x.npz']);d=np.load(T+'x.npz')
        for q in(0,70,105,200): G.append(d['G'][q]);H_.append(d['H'][q])
        d=dict(names=d['names'],G=np.array(G),H=np.array(H_),fps=120.,travel=0.);fr[k]=list(range(8))
    else: d=dict(np.load(C+k+'.npz'));N_=len(d['G'])-1;fr[k]=[int(round(N_*j/(K-1))) for j in range(K)]
    d={x:d[x] for x in('names','G','H','fps','travel') if x in d};d['G']=np.concatenate([d['G'],d['G'][-1:]]);d['H']=np.concatenate([d['H'],d['H'][-1:]]);hp=d['H'][:,1];d['cam']=np.c_[gf(hp[:,0],25,mode='nearest'),gf(hp[:,1],25,mode='nearest'),hp[:,0]*0];d['slide']=np.zeros(len(d['G']));d['travel']=0.
    if k=='CAPAS': d['cam']=np.c_[hp[:,:2],hp[:,0]*0]
    os.makedirs(T,exist_ok=True);np.savez(f'{T}/{k}.npz',**d);jobs+=[(k,v) for v in('front','side')]
def go(x):
    k,v=x;r=subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/fc_abc.py','C','/home/claude/work/FC/base_2k_cara.blend',f'{T}/{k}.npz',f'{T}/{k}_{v}',json.dumps(dict(view=v,frames=fr[k],w=W,h=H,samples=4,threads=1,prop='none'))],cwd='/home/claude/work',capture_output=True,text=True)
    if r.returncode: print(x,r.stderr[-400:])
with ThreadPoolExecutor(2) as e: list(e.map(go,jobs))
Hs=130;BH=24+Hs+2*H;cols=2;R=(len(JB)+1)//2;im=Image.new('RGB',(cols*(K*W+14),R*(BH+10)+40),(16,19,23));D=ImageDraw.Draw(im);D.text((8,9),'Estados de terror: '+('quieta, agachada y capas' if which=='quietos' else 'caminatas y carreras')+'.   Arriba de cada uno, la persona capturada (celeste = lado derecho; frente a la izquierda de cada casilla y perfil a la derecha). Abajo, ella de frente y de perfil.',fill='white',font=f2)
for j,(k,i,m,t) in enumerate(JB):
    x0=j%2*(K*W+14);y0=40+j//2*(BH+10);N_=fr[k][-1];D.text((x0+6,y0+3),k.replace('CAPAS','Look_* y Breath_Heavy')+'   '+t+('' if k=='CAPAS' else f'   {N_/120:.2f} s')+(f'   captura {i}' if i else ''),fill=(250,220,110),font=F)
    for c,f in enumerate(fr[k]):
        if i:
            for v in(0,1): sticks(D,x0+c*W+v*W//2,y0+24,i,m(f),v,W//2,Hs,'' )
        for r,v in enumerate(('front','side')): im.paste(Image.open(f'{T}/{k}_{v}/{f:05d}.png').convert('RGB'),(x0+c*W,y0+24+Hs+r*H))
        D.text((x0+c*W+4,y0+26+Hs),str(f) if k!='CAPAS' else ('izquierda','derecha','arriba','abajo','aire afuera','','aire adentro','')[c],fill=(220,220,160),font=f2)
im.save(out,quality=88);shutil.rmtree(T);print(im.size)
