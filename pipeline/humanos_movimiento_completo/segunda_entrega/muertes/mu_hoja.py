"""contact sheet of the candidates of a person: MUN=NN mu_hoja.py out.jpg k [tipo ...]   k diverse seeds of each kind"""
from mu_final import *;import json,mu_viz
from mu_asig import A
def rehacer(t,sd):
    nm,kw=A[MUN][t];G,H,sp=ST[nm](np.random.default_rng(1000+sd),**kw);r=run(G,H,sp);g,p,ts=final(G,H,sp,*r);return g,p,sp,ts
if __name__=='__main__':
    sk=mu_viz.Skin(MUN);rows=[];k=int(sys.argv[2])
    for t in sys.argv[3:] or A[MUN]:
        t,*s=t.split(':');R=json.load(open(f'/home/claude/work/V2/muertes/cand/{MUN}_{t}.json'))
        if s: pick=[int(x) for x in s[0].split(',')]
        else:
            X=np.array([r['forma'] for r in R]).reshape(len(R),-1,3);D=np.linalg.norm(X[:,None]-X[None],axis=3).mean(2);p=[int(D.sum(1).argmin())]
            while len(p)<min(k,len(R)): p.append(int(D[:,p].min(1).argmax()))
            pick=[R[i]['sd'] for i in p]
        for sd in pick:
            g,p,sp,ts=rehacer(t,sd);h=FK(g,p,p*0);T0=sp['T0'];st_=10 if t!='Slow' else 20;ix=list(np.r_[T0,T0+np.arange(1,15)*st_,len(g)-1]);rows.append((f'{MUN}{t}:{sd}',sk,g,h,ix,'f' if t in('Left','Right') else 's'));rows[-1]=rows[-1][:4]+(ix+[len(g)-1],)+rows[-1][5:]
    S=(118,92)
    from PIL import Image,ImageDraw
    W_=max(len(r[4]) for r in rows);im=Image.new('RGB',(W_*S[0],len(rows)*S[1]));d=ImageDraw.Draw(im)
    for j,(lb,_,g,h,ix,v) in enumerate(rows):
        for i,f in enumerate(ix): f=min(f,len(g)-1);vv='t' if i==len(ix)-1 else v;im.paste(Image.fromarray(mu_viz.img(sk,g[f],h[f],vv,S,2.05,h[f,1],.50)),(i*S[0],j*S[1]));d.text((i*S[0]+2,j*S[1]+1),(lb+' ' if i==0 else '')+str(f),fill=(0,0,0))
    im.save(sys.argv[1],quality=88)
