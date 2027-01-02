"""final sheets from the delivered files: mu_panel.py out.jpg clip[,clip..] views frames(rel list or 'fin')   one row per person"""
import sys,os,numpy as np;from PIL import Image,ImageDraw
sys.path.insert(0,'/home/claude/work/V2/muertes/s');import mu_viz
O='/home/claude/work/V2/muertes/H/'
def go(out,clips,view='s',mode='fin',ns=None,S=(170,120),step=10,cols=7,scale=2.1,zc=.5):
    ns=ns or [f'{i:02d}' for i in range(1,15)];T=[]
    for n in ns:
        sk=None
        for c in clips:
            f=f'{O}{n}/cmp/{c}.npz'
            if not os.path.exists(f): continue
            sk=sk or mu_viz.Skin(n);d=np.load(f);G,H=d['G'].astype(float),d['H'];
            if mode=='fin': T.append([(f'{n} {c}',sk,G,H,[len(G)-1]*len(view),view)])
            else: fr=list(range(0,len(G),step));T.append([(f'{n} {c}',sk,G,H,fr,v) for v in view])
    if mode=='fin':
        w=len(view);R=-(-len(T)//cols);im=Image.new('RGB',(cols*w*S[0],R*S[1]));d=ImageDraw.Draw(im)
        for q,r in enumerate(T):
            lb,sk,G,H,fr,v=r[0]
            for i,vv in enumerate(v): x,y=((q%cols)*w+i)*S[0],q//cols*S[1];im.paste(Image.fromarray(mu_viz.img(sk,G[-1],H[-1],vv,S,scale,H[-1,1],zc if vv!='t' else 0,tilt=30 if vv!='t' else 0)),(x,y));d.text((x+3,y+2),lb if i==0 else '',fill=(0,0,0))
        im.save(out,quality=90)
    else:
        rows=[x for r in T for x in r];mu_viz.strip(out,rows,sz=S,scale=scale,zc=zc)
if __name__=='__main__':
    a=sys.argv;go(a[1],a[2].split(','),a[3] if len(a)>3 else 'qt',a[4] if len(a)>4 else 'fin',a[5].split(',') if len(a)>5 and a[5]!='-' else None,step=int(a[6]) if len(a)>6 else 10)
