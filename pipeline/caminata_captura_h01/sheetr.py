import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=np.load('/home/claude/work/r0907.npz');ev=json.loads(str(d['ev']));L=90;l=ev['L'][0];r=ev['R'][0];a=l[0]-L
t=[('1 Contacto izq.',a+2),('2 Absorción',a+11),('3 Impulso',a+l[3]-4),('4 Vuelo',(a+l[3]+r[0])//2),('5 Contacto der.',r[0]+2),('6 Absorción',r[0]+11),('7 Impulso',r[0]+r[3]-4),('8 Vuelo',(r[0]+r[3]+l[0])//2)];t=[(n,int(f)%L) for n,f in t];print(t,ev);json.dump(t,open('/home/claude/work/fases_r.json','w'))
sp=json.dumps(dict(view='side',frames=[f for _,f in t],w=300,h=480,samples=14))
for w in 'ABC': subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'/home/claude/work/r0907_120.blend','/home/claude/work/r0907.npz',f'/home/claude/work/phr/{w}',sp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
im=Image.new('RGB',(2400,1490),(18,22,26));D=ImageDraw.Draw(im);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for c,(n,f) in enumerate(t):
    D.text((c*300+10,14),n,fill='white',font=F)
    for q,w in enumerate('ABC'): im.paste(Image.open(f'/home/claude/work/phr/{w}/{f:05d}.png').convert('RGB'),(c*300,50+q*480))
im.save('/home/claude/work/fases_carrera.png')
