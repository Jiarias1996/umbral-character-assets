"""bk_qa.py file ... : slide, floor, accelerations, knee of finished clips (same figures as qa.py)"""
import sys;_f=sys.argv[1:];sys.argv=['x','/nonexistent','/nonexistent'];exec(open('/home/claude/scripts/qa.py').read().split("print('%-22s")[0])
for f in _f: print(f.split('/')[-1],{k:round(float(v),1) for k,v in q(f).items()})
