"""single-panel labelled video: args out.mp4 title dir [fps]"""
import sys,json,glob,os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
out,title,d=sys.argv[1:4];fps=int(sys.argv[4]) if len(sys.argv)>4 else 30
L=json.load(open(d+'/labels.json'));fs=sorted(glob.glob(d+'/0*.png'));tmp=tempfile.mkdtemp()
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
for k,(f,l) in enumerate(zip(fs,L)):
    im=Image.open(f).convert('RGB');w,h=im.size;C=Image.new('RGB',(w,h+30),(20,20,22));C.paste(im,(0,30))
    ImageDraw.Draw(C).text((8,5),f"{title}: {l}",fill=(235,235,235),font=F);C.save(f'{tmp}/{k:05d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i',f'{tmp}/%05d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','23',out],check=True);print(out,len(fs))
