"""height and reach of every blow, before and after"""
import sys;sys.path[:0]=['/home/claude/work/V2/armas/sc','/home/claude/scripts'];import numpy as np,h_rt;from h_rt import FULL
HIT={'Punch_Jab':(('L',20),),'Punch_Cross':(('R',22),),'Punch_Hook':(('L',26),),'Punch_Uppercut':(('R',37),),'Punch_Combo':(('R',20),('L',42),('R',66)),'Punch_Desperate':(('L',34),),'Kick_Front':(('R',44),),'Kick_Round':(('R',46),),'Kick_Low':(('R',38),),'Kick_Shove':(('L',40),),'Knee_Strike':(('R',42),)}
for c,hs in HIT.items():
    for k,f in hs:
        o=[]
        for n in [f'{i:02d}' for i in range(2,15)]:
            r=[]
            for p in(f'/home/claude/work/H/{n}/cmp/{c}.npz',f'/home/claude/work/V2/armas/H/{n}/cmp/{c}.npz'):
                d=np.load(p);N=[str(x) for x in d['names']];H=d['H'];F=FULL[k];q=(H[:,N.index(F+'IndexProximal')]+H[:,N.index(F+'MiddleProximal')])/2 if 'Punch' in c else H[:,N.index(F+('LowerLeg' if 'Knee' in c else 'Toes'))];r+=[q[f,2],-(q[f,1]-H[0,1,1])]
                hd=H[f,N.index('Head'),2]
            o.append(f'{n}:{r[0]:.2f}>{r[2]:.2f} {r[1]:.2f}>{r[3]:.2f}')
        print(c,f,' | '.join(o))
