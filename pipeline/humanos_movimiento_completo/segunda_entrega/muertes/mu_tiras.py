"""dense strips of delivered clips: mu_tiras.py out.jpg NN,NN clip,clip [step] [view]"""
from mu_panel import *
def main(out,ns,cl,step=10,view=None,S=(100,84),mx=20,scale=2.1,zc=.5,dirs=None):
    rows=[]
    for n in ns:
        sk=mu_viz.Skin(n)
        for c in cl:
            f=next((f for f in((dirs or O)+f'{n}/cmp/{c}.npz',) if os.path.exists(f)),None)
            if not f: continue
            d=np.load(f);G,H=d['G'].astype(float),d['H'];v=view or('f' if c.endswith(('Left','Right')) else 's');st=step*(2 if 'Slow' in c else 1);fr=list(range(0,len(G),st))
            fr=fr[:mx-1]+[len(G)-1] if len(fr)>mx else fr;rows.append((f'{n} {c[6:] if c.startswith("Death") else c}',sk,G,H,fr,v))
    if os.environ.get('PIE'): S,scale,zc=(84,104),1.78,.84
    mu_viz.strip(out,rows,sz=S,scale=scale,zc=zc)
if __name__=='__main__': a=sys.argv;main(a[1],a[2].split(','),a[3].split(','),int(a[4]) if len(a)>4 else 10,a[5] if len(a)>5 and a[5]!='-' else None,mx=int(a[6]) if len(a)>6 else 20)
