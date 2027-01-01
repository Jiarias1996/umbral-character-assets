import sys
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/work/RP/';f=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',z);o=sys.argv[1]
def sheet(nm,rows,s=(252,404)):
    im=Image.new('RGB',(8*s[0],len(rows)*s[1]),(14,18,22));D=ImageDraw.Draw(im)
    for j,(q,t,fr) in enumerate(rows):
        for i,x in enumerate(fr): im.paste(Image.open(f'{R}{q}/{x:05d}.png').convert('RGB').resize(s,Image.LANCZOS),(i*s[0],j*s[1]))
        D.text((8,j*s[1]+8),t,fill='white',font=f(22))
    im.save(f'{o}/{nm}.jpg',quality=92)
w=[i*16 for i in range(8)];sheet('caminata_antes_ahora',[('wkb_side_A','Captura',w),('wka_side_C','Antes',w),('wkb_side_C','Ahora',w)])
w=[i*12 for i in range(8)];w=[x-x%2 for x in w if x<90];w=[i*10+(i%2)*0 for i in range(8)];sheet('carrera_antes_ahora',[('rnb_side_A','Captura',w),('rna_side_C','Antes',w),('rnb_side_C','Ahora',w)])
import numpy as np
for k,v,n in(('pr','gunr','recarga_pistola'),('sg','gunl','carga_escopeta')):
    import glob,os
    a=sorted(int(os.path.basename(x)[:5]) for x in glob.glob(f'{R}{k}_{v}_C/*.png'));c=120 if k=='pr' else 174;a=[x for x in a if x>=c];g=[a[int(i)] for i in np.linspace(0,len(a)-1,10)[1:9]];sheet(n,[(f'{k}_{v}_C','',g),(f'{k}_upper_C','De cerca',g)])
