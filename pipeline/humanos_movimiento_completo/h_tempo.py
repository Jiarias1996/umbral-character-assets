"""timing of each human: where every 60 fps frame of his clip falls in the 120 Hz original, with the exit points on whole frames"""
import json,re,numpy as np
from h_estilos import TEMPO
_j=json.load(open('/home/claude/work/RS/puntos_de_salida.json'));KP={'Walk':{60,126,192},'Run':{46},'Scared_Idle':{275},'Cower_Idle':{184}}
MOV=('Idle','Turn','Walk','Run','Strafe','Stealth')
def base(c):
    b=re.sub(r'^(Pistol|Shotgun)_(Low|Aim)_','',c);s=re.sub(r'_(Fire_Pump|Fire|Reload|Load|Pump)$','',b);return s if s!=b and s.startswith(('Walk','Strafe','Stealth')) else b
def tempo(n,c):
    t=TEMPO.get(n,1.);b=base(c.replace('Add_',''))
    if b in('Fire','Pump','Fire_Pump') or b.startswith(('Look_','Hit_')) and c.startswith(('Add','Look')): return 1.
    if b.startswith(('Hit','Knockdown','Death','Stagger')): return min(max(t,.95),1.05)   # gravity does not change
    if 'Run' in b: return 1+(t-1)*.5
    return t
def keys(n,c,L):
    k=sorted({0,L}|{x for x in KP.get(base(c),()) if x<L});t=tempo(n,c);fr=[0]
    for a,b in zip(k,k[1:]): fr.append(fr[-1]+max(1,round((b-a)/2/t)))
    return np.array(k,float),np.array(fr)
def frames(n,c,L):
    if L==0: return np.zeros(1)
    k,f=keys(n,c,L);return np.interp(np.arange(f[-1]+1),f,k)
def seg(n,c,L,s):   # second of the original clip -> second of his
    if L==0: return s
    if base(c)=='Scared_Idle': s=float(np.interp(s*60,[0,138,166],[0,275,332]))/120   # her file already had this exit moved half a frame
    k,f=keys(n,c,L);return round(float(np.interp(s*120,k,f))/60,4)
