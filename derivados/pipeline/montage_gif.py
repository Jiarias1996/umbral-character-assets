import sys,json,glob
from PIL import Image,ImageDraw
d,out=sys.argv[1],sys.argv[2];ms=int(sys.argv[3]) if len(sys.argv)>3 else 66
L=json.load(open(d+'/labels.json'));fs=sorted(glob.glob(d+'/0*.png'));fr=[]
for f,l in zip(fs,L):
    im=Image.open(f).convert('RGB');D=ImageDraw.Draw(im);D.rectangle((0,0,im.size[0],16),fill=(30,30,30));D.text((4,2),l,fill=(255,255,255));fr.append(im.quantize(colors=128,method=Image.Quantize.MEDIANCUT))
fr[0].save(out,save_all=True,append_images=fr[1:],duration=ms,loop=0,optimize=True);print(out,len(fr))
