"""rows for ex_look.py from EX/clips.json: ex_spec.py out.json 'clip:frame:view:bodyclip:bodyframe:zoom:dz' ..."""
import json,sys
C=json.load(open('/home/claude/work/EX/clips.json'))['clips'];o=[]
for i,a in enumerate(sys.argv[2:]):
    c,f,v,bc,bf,z,dz=(a.split(':')+['']*7)[:7];q=C[c];f=int(f);o.append([f"{i:02d}_{c.replace('Face_','')}_{f}",{k:x[f] for k,x in q['formas'].items()},float(v or 0),bc,int(bf or 0),{s:q['ojos'][s][f] for s in'LR'} if q['ojos'] else None,float(z or 2.2),float(dz or -.012)])
json.dump(o,open(sys.argv[1],'w'))
