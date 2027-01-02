"""search: MUN=NN mu_busca.py n_seeds [tipo ...]  -> cand/NN_tipo.npz with the accepted ones (Q not kept: seed and style are enough)"""
from mu_final import *;import json,time
from mu_asig import A
from mu_valida import clava
n=int(sys.argv[1]);tp=sys.argv[2:] or list(A[MUN]);O='/home/claude/work/V2/muertes/cand/';os.makedirs(O,exist_ok=True)
for t in tp:
    nm,kw=A[MUN][t];res=[];mot={}
    for sd in range(n):
        G,H,sp=ST[nm](np.random.default_rng(1000+sd),**kw);r=run(G,H,sp)
        def no(w): mot[w]=mot.get(w,0)+1
        if r is None: no('explota');continue
        g,p,ts=final(G,H,sp,*r);h=FK(g,p,p*0);zh,zc,zk=h[-1,1,2],h[-1,I['UpperChest'],2],h[-1,I['Head'],2]
        if zh>.34 or zc>.36 or zk>.24: no(f'alto');continue
        vd=(h[-1,I['Neck']]-h[-1,1]);dy=-vd[1]/np.linalg.norm(vd[:2]);dx=vd[0]/np.linalg.norm(vd[:2])
        if t=='Front' and dy<.35 or t=='Back' and dy>-.3 or t=='Left' and dx<.1 or t=='Right' and dx>-.1: no('otro lado');continue
        sv=gf(np.linalg.norm(np.diff(h[:,[1,I['Head'],I['UpperChest']]],axis=0),axis=2).max(1)*120,4);hh=h[:-1,I['Head'],2];qu=(sv<.38)&(np.arange(len(sv))>sp['T0']+24)&(hh>.42);run_=mx=0
        for x in qu: run_=run_+1 if x else 0;mx=max(mx,run_)
        if t!='Slow' and mx>42: no('se queda');continue
        if len(r[0])-1-ts<24: no('no se aquieta');
        fa=hito(h,sp['T0']);cv=max([0]+list(clava(g,h,len(g)-1).values())+list(clava(g,h,min(fa[0]+20,len(g)-1)).values()));res.append(dict(sd=sd,forma=forma(g,h).tolist(),n=len(g),T0=int(sp['T0']),cad=fa[0],cab=fa[1],ts=int(ts),par=mx,cv=int(cv),z=[round(float(x),3) for x in(zh,zc,zk)]))
    json.dump(res,open(f'{O}{MUN}_{t}.json','w'));print(MUN,t,nm,len(res),'/',n,mot,'cadera s',sorted(round((x['cad']-x['T0'])/120,2) for x in res)[::max(len(res)//4,1)],flush=True)
