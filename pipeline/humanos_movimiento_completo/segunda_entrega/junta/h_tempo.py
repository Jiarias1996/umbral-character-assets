"""timing of each human: where every 60 fps frame of his clip falls in the 120 Hz original, with the exit points on whole frames"""
import json,re,numpy as np
from h_estilos import TEMPO
_j=json.load(open('/home/claude/work/RS/puntos_de_salida.json'));KP={'Walk':{60,126,192},'Run':{46},'Scared_Idle':{275},'Cower_Idle':{184}}
MOV=('Idle','Turn','Walk','Run','Strafe','Stealth')
def base(c):
    b=re.sub(r'^(Pistol|Shotgun)_(Low|Aim)_','',c);s=re.sub(r'_(Fire_Pump|Fire|Reload|Load|Pump)$','',b);return s if s!=b and s.startswith(('Walk','Strafe','Stealth')) else b
import os
FK={}
def _kp(n,c):
    b=base(c)
    if b in('Scared_Idle','Cower_Idle'):
        if n not in FK: FK[n]=json.load(open(f'/home/claude/work/F/{n}/joins.json'))['KP']
        return {FK[n][b]}
    return KP.get(b,())
def tempo(n,c):
    t=TEMPO.get(n,1.);b=base(c.replace('Add_',''))
    if b in('Fire','Pump','Fire_Pump') or b.startswith(('Look_','Hit_')) and c.startswith(('Add','Look')): return 1.
    if b.startswith(('Hit','Knockdown','Death','Stagger')): return 1.   # gravity does not change
    if 'Run' in b: return 1+(t-1)*.5
    return t
def keys(n,c,L):
    k=sorted({0,L}|{x for x in _kp(n,c) if x<L});t=tempo(n,c);fr=[0]
    for a,b in zip(k,k[1:]): fr.append(fr[-1]+max(1,round((b-a)/2/t)))
    return np.array(k,float),np.array(fr)
def frames(n,c,L):
    if L==0: return np.zeros(1)
    k,f=keys(n,c,L);return np.interp(np.arange(f[-1]+1),f,k)
def seg(n,c,L,s):   # second of the original clip -> second of his
    if L==0: return s
    k,f=keys(n,c,L);return round(float(np.interp(s*120,k,f))/60,4)
