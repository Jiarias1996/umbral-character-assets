"""slips back: head pulled away from the blow, feet almost still: p2_atras.py take..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,10);J=S.J;o=[]
    for a in range(5,S.n-60,4):
        l=unit(((J['Lth']-J['Rth'])[a])*[1,1,0]);fw=np.array([l[1],-l[0],0]);d=(J['head'][a:a+50]-J['head'][a])@fw;b=int(d.argmin());
        if d[b]>-.17 or b<8: continue
        h=(J['hips'][a+b]-J['hips'][a])@fw;gl=min((J[s+'hand']-J['neck'])[a:a+b,2].min() for s in'LR');ex=max(np.linalg.norm((J[s+'hand']-J[s+'ua']),axis=1)[a:a+b].max() for s in'LR');st=(J['Lft']-J['Rft'])[a]
        if gl<-.35: continue
        l1=unit(((J['Lth']-J['Rth'])[a+b])*[1,1,0]);tu=np.degrees(np.arctan2(l[0]*l1[1]-l[1]*l1[0],l@l1))
        o.append((-abs(d[b])*120/b+max(0,ex-.4)*3+abs(tu)/60,a,f"{i} {a}-{a+b} cabeza {d[b]:.2f} en {b} cadera {h:.2f} gira {tu:.0f} mano {gl:.2f} brazo {ex:.2f} pies ad {st@fw:.2f} ancho {st@l:.2f}"))
    r=[]
    for s,a,t in sorted(o):
        if all(abs(a-x)>40 for x,_ in r): r.append((a,t))
        if len(r)>3: break
    return [t for _,t in r]
for i in sys.argv[1:]: print('\n'.join(go(i)))
