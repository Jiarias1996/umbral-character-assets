"""lado a lado: es_lado.py out K clip vistas NN,.."""
import sys,os;sys.path.insert(0,'/home/claude/work/V2/estados/scr')
from es_ver import tira
o,K,c,v=sys.argv[1:5];ns=sys.argv[5].split(',') if len(sys.argv)>5 else [f'{i:02d}' for i in range(1,15)];H='/home/claude/work/V2/estados/H/'
tira(o,[(n,f'{H}{n}/cmp/{x}.npz',n+' '+x[-9:],v) for n in ns for x in c.split(',')],int(K),int(os.environ.get('W',66)),int(os.environ.get('H',118)))
