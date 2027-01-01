import sys,json;sys.path.insert(0,'/home/claude/scripts')
from src import *
for z in sys.argv[1:]:
    d=np.load(z);N=[str(x) for x in d['names']];H=d['H'];L=len(H)-1;ev=json.loads(str(d['ev']))
    for s,F in(('L','Left'),('R','Right')):
        k=ang(H[:,N.index(F+'LowerLeg')]-H[:,N.index(F+'UpperLeg')],H[:,N.index(F+'Foot')]-H[:,N.index(F+'LowerLeg')])[:L];q=ang(d[f'ref_{s}sh']-d[f'ref_{s}th'],d[f'ref_{s}ft']-d[f'ref_{s}sh'])[:L]
        print(z.split('/')[-1],s,'dif',round(float(np.abs(k-q).mean()),1),'al apoyar',[f'{k[e[0]%L]:.0f}/{q[e[0]%L]:.0f}' for e in ev[s]],'medio apoyo',[f'{k[(e[0]+e[3]//2)%L]:.0f}/{q[(e[0]+e[3]//2)%L]:.0f}' for e in ev[s]],'12 antes',[f'{k[(e[0]-12)%L]:.0f}/{q[(e[0]-12)%L]:.0f}' for e in ev[s]],'impulso',[f'{k[(e[0]+e[3]-10)%L]:.0f}/{q[(e[0]+e[3]-10)%L]:.0f}' for e in ev[s]])
