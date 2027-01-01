import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
for out,ks in(('fases_laterales.png',[('sl','Lateral izquierdo','front'),('sr','Lateral derecho','front')]),('fases_sigilo.png',[('k136','Sigilo, perfil','side'),('k136','Sigilo, frente','front')])):
    W,H=300,480;im=Image.new('RGB',(W*8,(H*3+46)*len(ks)),(18,22,26));D=ImageDraw.Draw(im)
    for r,(k,t,v) in enumerate(ks):
        L={'sl':122,'sr':122,'k136':144}[k];fr=[round(i*L/8)//2*2 for i in range(8)];y=r*(H*3+46)
        for q,w in enumerate('ABC'):
            subprocess.run(['/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/abc.py',w,f'{k}_120.blend',f'{k}.npz',f'ph5/{k}_{v}_{w}',json.dumps(dict(view=v,frames=fr,w=W,h=H,samples=8))],capture_output=True)
            for c,f in enumerate(fr):
                im.paste(Image.open(f'ph5/{k}_{v}_{w}/{f:05d}.png').convert('RGB'),(c*W,y+46+q*H))
                if q==0: D.text((c*W+10,y+12),(t+'  ' if c==0 else '')+f'{f/120:.2f} s',fill='white',font=F)
    im.save(out)
