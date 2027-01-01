import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=np.load('/home/claude/work/c0702.npz');ev=json.loads(str(d['ev']));L=261;el,er=ev['L'][0],ev['R'][1]
ic=el[0];to=ic+el[3];oto=ev['R'][0][0]+ev['R'][0][3];ohs=er[0];nx=ev['L'][1][0]
ph=[('1 Initial Contact',ic+2),('2 Loading Response',(ic+oto)//2+2),('3 Mid Stance',oto+(ic+el[2]-oto)//2),('4 Terminal Stance',(ic+el[2]+ohs)//2),('5 Pre-Swing',(ohs+to)//2),('6 Initial Swing',to+(nx-to)//6),('7 Mid Swing',to+(nx-to)//2),('8 Terminal Swing',to+5*(nx-to)//6)]
print(ph,'TO',to,'oTO',oto,'oHS',ohs,'next',nx);json.dump(ph,open('/home/claude/work/phases.json','w'))
fr=[int(p[1]) for p in ph];sp=json.dumps(dict(view='side',frames=fr,w=300,h=480,samples=20))
for w in 'ABC': subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,'/home/claude/work/c0702_120.blend','/home/claude/work/c0702.npz',f'/home/claude/work/ph/{w}',sp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
im=Image.new('RGB',(2400,1490),(18,22,26));D=ImageDraw.Draw(im);F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for c,(n,f) in enumerate(ph):
    D.text((c*300+10,14),n,fill='white',font=F)
    for r,w in enumerate('ABC'): im.paste(Image.open(f'/home/claude/work/ph/{w}/{f:05d}.png').convert('RGB'),(c*300,50+r*480))
im.save('/home/claude/work/fases.png')
