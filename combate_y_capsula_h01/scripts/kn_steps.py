"""short steps in guard, left foot ahead: displacement fwd/back 20-50 cm in 40-70 frames, same stance before and after"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
for i in sys.argv[1:]:
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,10);J=S.J;hp=J['hips'];vf={s:np.linalg.norm(np.gradient(J[s+'toe'],axis=0),axis=1)*120 for s in'LR'};R=[]
    for mir in(1,-1):
        A,Bf=('L','R') if mir==1 else('R','L')
        for a in range(10,S.n-80,4):
            for L in(44,54,64):
                b=a+L;l=unit((J['Lth']-J['Rth'])[a]*[1,1,0]);fw=np.array([l[1],-l[0],0]);l1=unit((J['Lth']-J['Rth'])[b]*[1,1,0]);tu=abs(np.degrees(np.arctan2(l[0]*l1[1]-l[1]*l1[0],l@l1)));d=hp[b]-hp[a]
                if tu>14: continue
                e=(J[A+'ft']-J[Bf+'ft']);e0,e1=e[a],e[b];ax=unit(e0*[1,1,0]);
                if e0@fw<.12 or e1@fw<.12: continue
                y=d@fw;x=abs(d@l)
                if abs(y)<.18 or x>.12: continue
                still=max(min(vf[s][a-4:a+5].mean(),9) for s in'LR')+max(vf[s][b-4:b+5].mean() for s in'LR');gh=min((J[s+'hand']-J['neck'])[a:b,2].min() for s in'LR')
                if gh<-.5: continue
                R.append((still+np.linalg.norm((e1-e0)[:2])*3+tu/20+x*3,'F' if y>0 else 'B',f"{i} {'esp' if mir<0 else ''} {a}-{b} y{y:+.2f} x{x:.2f} gira{tu:.0f} sep {e0@fw:.2f}>{e1@fw:.2f} quieto {still:.2f} man {gh:.2f}"))
    for k in'FB': print('\n'.join(k+f' {s:.2f} '+t for s,q,t in sorted([r for r in R if r[1]==k])[:3]))
