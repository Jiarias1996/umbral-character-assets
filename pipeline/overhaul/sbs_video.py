"""side-by-side video: args out.mp4 title_left dirA title_right dirB [fps]. Pads the shorter clip per segment with its last frame."""
import sys,json,glob,os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont
out,tl,A,tr,Bd=sys.argv[1:6];fps=int(sys.argv[6]) if len(sys.argv)>6 else 30
def segs(d):
    L=json.load(open(d+'/labels.json'));fs=sorted(glob.glob(d+'/0*.png'));S=[]
    for f,l in zip(fs,L):
        if not S or S[-1][0]!=l: S.append([l,[]])
        S[-1][1].append(f)
    return S
SA=segs(A);SB=segs(Bd);tmp=tempfile.mkdtemp();k=0
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
except Exception: F=ImageFont.load_default()
for i in range(max(len(SA),len(SB))):
    a=SA[i] if i<len(SA) else None;b=SB[i] if i<len(SB) else None
    n=max(len(a[1]) if a else 0,len(b[1]) if b else 0)
    for j in range(n):
        ia=Image.open(a[1][min(j,len(a[1])-1)]).convert('RGB') if a else None;ib=Image.open(b[1][min(j,len(b[1])-1)]).convert('RGB') if b else None
        w,h=(ia or ib).size;C=Image.new('RGB',(w*2+6,h+30),(20,20,22));D=ImageDraw.Draw(C)
        if ia: C.paste(ia,(0,30))
        if ib: C.paste(ib,(w+6,30))
        D.text((8,5),f"{tl}: {a[0] if a else '-'}",fill=(235,235,235),font=F);D.text((w+14,5),f"{tr}: {b[0] if b else '-'}",fill=(235,235,235),font=F)
        C.save(f'{tmp}/{k:05d}.png');k+=1
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i',f'{tmp}/%05d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','23',out],check=True);print(out,k)
