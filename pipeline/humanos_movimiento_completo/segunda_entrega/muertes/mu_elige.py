"""joint choice: one seed per person and kind so that no two final poses look alike (also mirrored).  fixed picks in eleccion_fija.json, vetoes in vetos.json"""
import json,os,glob,numpy as np
from mu_asig import A
O='/home/claude/work/V2/muertes/cand/';fx=json.load(open(O+'fija.json')) if os.path.exists(O+'fija.json') else {};vt=json.load(open(O+'vetos.json')) if os.path.exists(O+'vetos.json') else {}
KEYS=['Head','UpperChest','LeftLowerArm','RightLowerArm','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot'];MI=[0,1,3,2,5,4,7,6,9,8];wt=np.array([1.2,1,.8,.8,1,1,1.1,1.1,1.1,1.1]);wt/=wt.sum()
C={}
for n in A:
    for t in A[n]:
        f=f'{O}{n}_{t}.json'
        if not os.path.exists(f): continue
        R=[r for r in json.load(open(f)) if r['sd'] not in vt.get(f'{n}_{t}',[])]
        if f'{n}_{t}' in fx: R=[r for r in R if r['sd']==fx[f'{n}_{t}']]
        for r in R: r['X']=np.array(r['forma']);r['M']=r['X'][MI]*[-1,1,1];dt=(r['cad']-r['T0'])/120;r['q']=0. if (dt<1.15 or t=='Slow') else -.25;r['q']-=.0008*max(r['n']-420,0) if t!='Slow' else 0;r['q']-=.004*max(r.get('cv',0)-14,0)
        if R: C[n,t]=R
def dist(a,b): return min((np.linalg.norm(a['X']-b['X'],axis=1)*wt).sum(),(np.linalg.norm(a['M']-b['X'],axis=1)*wt).sum()+.04)
k=list(C);g=np.random.default_rng(0);best=None
def score(S,i,r):
    d=np.array([dist(r,S[j])+(0 if (k[i][1]==j[1] or {k[i][1],j[1]}<={'Left','Right'}) else .07)+(0.03 if j[0]!=k[i][0] else 0) for j in S if j!=k[i]]);d=np.sort(d)[:4];return d[0]*1.5+d.mean()*.5+r['q']
for rep in range(4):
    S={x:C[x][g.integers(len(C[x]))] for x in k}
    for it in range(8):
        ch=0
        for i in g.permutation(len(k)):
            s=[score(S,i,r) for r in C[k[i]]];j=int(np.argmax(s))
            if C[k[i]][j] is not S[k[i]]: S[k[i]]=C[k[i]][j];ch+=1
        if not ch: break
    tot=min(score(S,i,S[k[i]]) for i in range(len(k)))+.2*np.mean([score(S,i,S[k[i]]) for i in range(len(k))])
    if best is None or tot>best[0]: best=(tot,S)
S=best[1];pr=sorted((round(float(dist(S[a],S[b])),3),'_'.join(a),'_'.join(b)) for q,a in enumerate(k) for b in k[q+1:]);print('parejas mas parecidas (m)',pr[:14])
for t in('Back','Front','Left','Right','Collapse','Slow'): w=[S[x] for x in k if x[1]==t];print(t,'duracion',[round(r['n']/120,2) for r in w],'cadera s',[round((r['cad']-r['T0'])/120,2) for r in w])
json.dump({'_'.join(x):S[x]['sd'] for x in k},open(O+'eleccion.json','w'),indent=0)
