import sys,numpy as np;sys.path.insert(0,'/home/claude/scripts')
from h_tempo import frames
B='/home/claude/work/V2/heridos/H/'
for n in [f'{i:02d}' for i in range(1,15)]:
    o=[]
    for c in('Injured_Walk','Limp_Walk','Limp_Run'):
        d=np.load(f'{B}{n}/cmp/{c}.npz');L=len(d['H'])-1;T=(len(frames(n,c,L))-1)/60;o.append(f"{c} {abs(float(d['travel']))/T:.2f} m/s bucle {T:.2f}s")
    d=np.load(f'{B}{n}/cmp/Injured_Idle.npz');N=list(d['names']);H=d['H'];L=len(H)-1;r=lambda b:np.round(np.ptp(H[:,N.index(b)],axis=0)*1000).astype(int).tolist();o.append(f"quieto {(len(frames(n,'Injured_Idle',L))-1)/60:.1f}s mueve mm cadera {r('Hips')} pecho {r('UpperChest')} cabeza {r('Head')}");print(n,' | '.join(o))
