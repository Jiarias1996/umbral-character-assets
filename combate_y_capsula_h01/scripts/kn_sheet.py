"""kn_sheet.py out.png width cols view clip:f,f,f ... (render of a few frames; frames may be n1-n2/k)"""
import sys,subprocess,json,os,hashlib
from PIL import Image,ImageDraw
import numpy as np
out,w,cols,*jobs=sys.argv[1:];w=int(w);cols=int(cols);h=round(w*1.34);T=[]
for j in jobs:
    c,v,fr,*who=j.split(':');f=f'/home/claude/work/KN/cmp/{c}.npz'
    if '-' in fr: a,b=fr.split('/')[0].split('-');F=[int(x) for x in np.linspace(int(a),int(b),int(fr.split('/')[1]))]
    else: F=[int(x) for x in fr.split(',')]
    d='/tmp/kn_r/'+hashlib.md5((f+str(os.path.getmtime(f))+v+str(w)).encode()).hexdigest()
    r=subprocess.run(['nice','-n','5','/home/claude/bpyenv/bin/python','-I','/home/claude/scripts/kn_abc.py','C','/home/claude/work/X/base_2k_expr.blend',f,d,json.dumps(dict(view=v,frames=F,w=w,h=h,samples=4,threads=2,prop='none'))],capture_output=True,text=True)
    if 'DONE' not in r.stdout: print((r.stdout+r.stderr)[-1500:])
    for x in F:
        im=Image.open(f'{d}/{x:05d}.png').convert('RGB');ImageDraw.Draw(im).text((4,4),f'{c} {x}',fill=(255,255,0));T.append(im)
R=-(-len(T)//cols);S=Image.new('RGB',(cols*w,R*h))
for i,x in enumerate(T): S.paste(x,(i%cols*w,i//cols*h))
S.save(out);print(S.size)
