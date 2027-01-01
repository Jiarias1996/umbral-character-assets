"""joins of the new clips (pose and speed, root-relative), untouched legs in the moving actions, and how the layers behave over each loop"""
import sys,os;sys.path.insert(0,'/home/claude/scripts');sys.argv=['x'];from bk_actions import *
def get(k):
    for p in('/home/claude/work/BK/arm/','/home/claude/work/BK/cmp/',W_+'arm/',W_+'cmp/'):
        if os.path.exists(p+k+'.npz'): d=np.load(p+k+'.npz');return d['G'],d['H']
def rel(g,h): return g,h-h[0]
bad=[];mx=[0,0,0];cnt=0
def join(a,b,ia=-1,ib=0):
    global cnt
    A,B=get(a),get(b);g,h=rel(A[0][ia],A[1][ia]);g2,h2=rel(B[0][ib],B[1][ib]);m=np.linalg.norm(h-h2,axis=1).max()*1000;r=np.degrees(Ro.from_matrix(tr(g)@g2).magnitude()).max()
    va=(A[1][ia]-A[1][ia-1])*120;vb=(B[1][ib+1]-B[1][ib])*120;dv=np.linalg.norm(va-vb,axis=1)[1:].max();cnt+=1
    for i,x in enumerate((m,r,dv)): mx[i]=max(mx[i],x)
    print(f'{a} -> {b}: {m:.3f} mm {r:.3f} grados, cambio de velocidad {dv:.2f} m/s')
for w in('','Pistol_Low_','Pistol_Aim_','Shotgun_Low_','Shotgun_Aim_'):
    for a,b in(('Idle','Walk_Back_Start'),('Walk_Back_Start','Walk_Back'),('Walk_Back','Walk_Back'),('Walk_Back','Walk_Back_Stop'),('Walk_Back_Stop','Idle')): join(w+a,w+b)
for w in ACTS:
    for act in ACTS[w]:
        for n in MOV: k=f'{w}_{n}_{act}';join(f'{w}_{n}',k);join(k,f'{w}_{n}')
print('EMPALMES',cnt,'max',[round(float(x),3) for x in mx])
lo=[i for i,n in enumerate(N) if n not in UP];e=0
for w in ACTS:
    for act in ACTS[w]:
        for n in MOV:
            G,H=get(f'{w}_{n}_{act}');g,h=get(f'{w}_{n}');l=len(g)-1;q=np.arange(len(G)-1)%l;e=max(e,np.abs(G[:-1][:,lo]-g[q][:,lo]).max())
print('piernas distintas del movimiento base:',float(e))
