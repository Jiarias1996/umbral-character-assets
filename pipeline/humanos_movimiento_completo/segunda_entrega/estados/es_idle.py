"""quieto de cada uno: toma propia, todo el bucle; en el cuadro 0 y en el ultimo, la pose de Idle de hoy"""
import sys;sys.path.insert(0,'/home/claude/work/V2/estados/scr')
from es_cap import *
NE=("Neutral_ID",1200,2400)
ID_=dict([
 ('01',dict(t='113_21',a=10,b=1350,ref=(0,1360),gain=.8,gh=.55,resp=4.1)),
 ('02',dict(t='40_10',a=3900,b=5000,ref=(3900,5000),gain=.7,gh=.6,resp=3.5)),
 ('03',dict(t='Followed_ID',a=1180,b=2460,ref=(1180,2460),gain=.5,gh=.55,resp=3.1,aref=NE)),
 ('04',dict(t='111_28',a=520,b=1890,ref=(0,300),gain=.8,gh=.7,resp=4.0)),
 ('05',dict(t='40_10',a=4900,b=6000,ref=(4900,6000),aref=(20,200),gain=.7,gh=.6,resp=4.4)),
 ('06',dict(t='137_41',a=1900,b=3200,ref=(1900,3200),gain=.8,gh=.7,resp=4.6)),
 ('07',dict(t='137_23',a=3000,b=4480,ref=(3000,4480),aref=(0,200),gain=.6,gh=.6,resp=4.2,rate=1.1)),
 ('08',dict(t='40_11',a=4800,b=5840,ref=(4800,5840),gain=.75,gh=.65,resp=4.1)),
 ('09',dict(t='Depressed_ID',a=1100,b=2500,ref=(1100,2500),gain=.9,gh=.8,resp=4.8,aref=NE)),
 ('10',dict(t='77_02',a=4,b=925,ref=(4,925),gain=.5,gh=.6,resp=4.2,rate=.9)),
 ('11',dict(t='40_11',a=900,b=1990,ref=(900,1990),gain=.7,gh=.6,resp=4.3)),
 ('12',dict(t='137_32',a=2050,b=3150,ref=(2050,3150),gain=.7,gh=.6,resp=3.7)),
 ('13',dict(t='137_19',a=4150,b=5300,ref=(4150,5300),gain=.55,gh=.6,resp=3.2)),
 ('14',dict(t='137_28',a=560,b=1560,ref=(560,1560),gain=.75,gh=.65,resp=3.6)),
])
def idle(nn,e=80):
    k=dict(ID_[nn]);r=k.pop('resp');a=cap(k.pop('t'),k.pop('a'),k.pop('b'),k.pop('ref'),**{'lim':(.075,.04),**k});return breath(ends(a,e,e),r)
if __name__=='__main__':
    from es_ver import tira
    F=[]
    for n in sys.argv[2].split(','): G,H,o=finish(idle(n));print(n,len(G)/120,o);F.append(('01',dict(G=G,H=H),'q'+n,'fs'))
    tira(sys.argv[1],F,16,64,118)
