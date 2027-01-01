"""phase sheet of the half turns, from the rendered frames (nearest available frame)"""
from PIL import Image
import numpy as np,os
R='/home/claude/work/RU/';im=Image.new('RGB',(192*12,307*4))
rows=[('ua','front',[50,86,100,112,122,132,142,152,164,176,200,236]),('ua','front',[252,276,292,302,312,322,334,346,360,376,396,436]),('ub','side',[100,124,144,160,176,192,208,224,240,264,296,328]),('ub','side',[474,500,520,536,552,568,584,600,620,644,680,720])]
for r,(k,v,f) in enumerate(rows):
    h=np.array(sorted(int(x[:5]) for x in os.listdir(f'{R}{k}_{v}_C')))
    for c,i in enumerate(f): im.paste(Image.open(f'{R}{k}_{v}_C/{h[abs(h-i).argmin()]:05d}.png').convert('RGB').resize((192,307)),(192*c,307*r))
im.save('/home/claude/umbral-character-assets/medias_vueltas_captura_h01/img/fases_medias_vueltas.png');im.save('/tmp/fg180.png')
for k,v,n in(('ua','front',490),('ub','side',874)):
    a=[np.asarray(Image.open(f'{R}{k}_{v}_C/{i:05d}.png').convert('L'),float) for i in range(0,n,4)];d=np.array([abs(x-y).mean() for x,y in zip(a,a[1:])]);print(k,np.percentile(d,[5,50,95,100]).round(1),[int(i)*4 for i in np.argsort(-d)[:5]])
