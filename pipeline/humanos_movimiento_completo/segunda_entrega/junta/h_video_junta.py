"""puts the tiles of the 14 together, sections in parallel: h_video_junta.py tiles out.mp4 [only]"""
import sys,os,subprocess,shutil
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
V,OUT=sys.argv[1:3];ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None;VA='/home/claude/work/H/vid';ft=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);W,Ht,T=1280,720,56;BG=(14,18,22);N=[f'{i:02d}' for i in range(1,15)]
WHO=['la original','enérgico','nerviosa','fuerte, cansada','pesado, lento','seguro','precisa','tranquilo','apesadumbrada','militar','relajado','viejo','tenso','decidida']
HE=['costado','brazo','abdomen','costado','vientre','costado','costillas','hombro','agotada','cabeza','muslo','agotado','abdomen','costado']
S=[('T','Los 14 humanos','heridos nuevos, muertes propias y todo el repertorio'),
('A:b1','Heridos, antes','así estaban',75),('h1','Heridos, ahora','cada uno con su herida',0,HE),('h2','Heridos, quietos','',0,HE),('h3','Renguear','de tomas reales de rengueo',0,HE),('h4','Un tropezón','',0,HE),('h5','Correr rengueando','',0,HE),
('m1','Muertes: de frente','cae hacia atrás'),('m2','Muertes: por la espalda','cae hacia adelante'),('m3','Muertes: de costado',''),('m4','Muertes: se desploma',''),('m5','Muertes: lenta',''),('m6','Derribo hacia atrás, y se levanta',''),('m7','Derribo de frente, y se levanta',''),('g1','Golpes recibidos','de frente, de costado, tambaleo'),
('e1','Quietos','cada uno tiene el suyo'),('e2','Gestos',''),('e3','Gestos',''),('e4','Mirar alrededor',''),('e5','Alerta',''),('e6','Miedo',''),('e7','Caminar con miedo',''),('e8','Correr con miedo',''),('e9','Esconderse',''),
('w1','Caminar','cada uno a su velocidad'),('w2','Correr',''),('w3','Sigilo',''),('w4','Girar caminando',''),('f1','Puños',''),('f2','Patadas y cubrirse',''),('k1','Cuchillo',''),('k2','Cuchillo','estocada y al caído'),
('p1','Pistola baja',''),('p2','Apuntar, disparar y recargar',''),('p3','Heridos con pistola','',0,HE),('s1','Escopeta',''),('s2','Disparar, bombear y cargar','')]
def one(a):
    k,s=a;O=f'{OUT}.d/{k:02d}';shutil.rmtree(O,ignore_errors=True);os.makedirs(O)
    if s[0]=='T':
        im=Image.new('RGB',(W,Ht),BG);D=ImageDraw.Draw(im);D.text((W/2,Ht/2-26),s[1],fill='white',font=ft(40),anchor='mm');D.text((W/2,Ht/2+30),s[2],fill=(170,175,180),font=ft(22),anchor='mm')
        for i in range(45): im.save(f'{O}/{i:05d}.jpg',quality=93)
        n=45
    elif s[0][:2]=='A:':   # a piece of the first delivery's video
        n=s[3];subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','13.0','-i',os.environ['VIEJO'],'-frames:v',str(n),'-start_number','0','-q:v','2',O+'/%05d.jpg'],check=True)
        for q in range(n):
            im=Image.open(f'{O}/{q:05d}.jpg').convert('RGB');D=ImageDraw.Draw(im);D.rectangle([0,0,W,T-1],fill=BG);D.text((14,14),s[1],fill=(255,190,120),font=ft(24));D.text((W-14,18),s[2],fill=(170,175,180),font=ft(18),anchor='ra');im.save(f'{O}/{q:05d}.jpg',quality=93)
    else:
        r=(VA+'/'+s[0][2:]) if s[0][:2]=='A:' else V+'/'+s[0];n=min(len(os.listdir(r+'/'+h)) for h in N);n=min(n,s[3]) if len(s)>3 and s[3] else n;L=s[4] if len(s)>4 else WHO
        for q in range(n):
            im=Image.new('RGB',(W,Ht),BG);D=ImageDraw.Draw(im);D.text((14,14),s[1],fill=(255,190,120) if 'antes' in s[1] else 'white',font=ft(24));D.text((W-14,18),s[2],fill=(170,175,180),font=ft(18),anchor='ra')
            for j,h in enumerate(N):
                a=Image.open(f'{r}/{h}/{q:04d}.jpg');c=7 if a.width<200 else 5;w,hh=(182,330) if c==7 else (255,216);x,y=(j%c)*(w+1),T+(j//c)*(hh+2)
                if c==5 and j>=10: x+=w//2
                im.paste(a if a.size==(w,hh) else a.crop((0,0,w,hh)),(x,y));ly=y if c==7 else y+hh-20;D.rectangle([x,ly,x+w-1,ly+19],fill=(14,18,22));D.text((x+5,ly+2),h+'  '+L[j],fill=(150,220,160),font=ft(12))
            im.save(f'{O}/{q:05d}.jpg',quality=93)
    m=f'{OUT}.d/{k:02d}.mp4';subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','1','-framerate','30','-i',O+'/%05d.jpg','-c:v','libx264','-crf','22','-preset','medium','-g','60','-pix_fmt','yuv420p',m],check=True);shutil.copy(f'{O}/{n//2:05d}.jpg',f'{OUT}.d/{k:02d}_{s[0].replace(":","")}.jpg');shutil.rmtree(O);return k,n
if __name__=='__main__':
    os.makedirs(OUT+'.d',exist_ok=True);J=[(k,s) for k,s in enumerate(S) if ONLY is None or s[0] in ONLY]
    with Pool(int(os.environ.get('NP','4'))) as p: R=p.map(one,J,chunksize=1)
    if ONLY is None:
        open(OUT+'.d/l.txt','w').write(''.join(f"file '{OUT}.d/{k:02d}.mp4'\n" for k,_ in J));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',OUT+'.d/l.txt','-c','copy','-movflags','+faststart',OUT],check=True)
    print(sum(n for _,n in R)/30)
