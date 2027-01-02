"""new step bases on humano 01 with the solver of the previous round (gp_build), written to src/"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import gp_build as gb
from gp_build import *
gb.OUT='/home/claude/work/V2/muertes/src/'
Z0=IDLE[1]*[1,1,0]
def Hit_Front__B(): r=clipit('Hit_Front__B',('76_03',2,1000),((0,112),(8,126),(26,148),(50,172),(84,206),(110,232),(124,246)),(0,9),(60,116),(10,95),60,B=IDLE,o1=('L',70),ov=jolt(.8,tx=-11),amp=.1);out('Hit_Front__B',r,None,Z0)
def Hit_Back__B(): r=clipit('Hit_Back__B',('142_02',2,700),((0,282),(18,299),(50,332),(86,370),(120,408),(146,436),(158,450)),(0,20),(96,152),(100,220),290,B=IDLE,o1=('L',100),ov=jolt(.9,tx=11),amp=.1);out('Hit_Back__B',r,None,Z0)
def Hit_Left__B(nm='Hit_Left__B',mirror=False,keys=((0,150),(9,168),(36,206),(64,240),(92,272),(118,300),(130,312))): r=clipit(nm,('19_03',60,560),keys,(0,8),(56,118),(60,110),80,B=IDLE,o1=('R' if not mirror else 'L',60),mirror=mirror,ov=jolt(.8,ty=(9 if mirror else -9)),amp=.15);out(nm,r,None,Z0)
def Hit_Right__B(): Hit_Left__B('Hit_Right__B',True,((0,152),(8,168),(33,206),(60,240),(86,272),(110,300),(122,312)))
def Stagger_Back__B(): r=clipit('Stagger_Back__B',('76_03',2,1000),((0,112),(8,126),(40,166),(84,226),(130,282),(176,336),(214,378),(226,390)),(0,9),(150,218),(10,95),60,B=IDLE,o1=('L',160),ov=jolt(1.2,tx=-14,ty=-3),amp=.05);out('Stagger_Back__B',r,None,Z0)
def Hit_Front__C(): r=clipit('Hit_Front__C',('76_11',2,500),((0,58),(8,78),(30,108),(52,136),(86,182),(108,206),(122,216)),(0,10),(42,108),(440,495),30,B=IDLE,o1=('R',58),ov=jolt(1,tx=-9,ty=8),amp=.1,mirror=True);out('Hit_Front__C',r,None,Z0)
# the same steps without the hand keys of the blow: the blow is simulated on each body (mu_golpe.py)
LEG=[('thL','y',[(0,0),(8,0),(25,-3.5),(44,0),(300,0)]),('thR','y',[(0,0),(8,0),(25,3.5),(44,0),(300,0)])]
def hf(nm,**k): r=clipit(nm,('76_11',2,500),((0,58),(9,80),(34,112),(54,136),(88,182),(112,206),(126,216)),(0,10),(44,112),(440,495),30,B=IDLE,amp=.1,**k);out(nm,r,None,Z0)
def a_Hit_Front__a(): hf('Hit_Front__a',o1=('L',60))
def a_Hit_Front__c(): hf('Hit_Front__c',o1=('R',60),mirror=True)
def a_Hit_Front__b(): r=clipit('Hit_Front__b',('76_03',2,1000),((0,112),(8,126),(26,148),(50,172),(84,206),(110,232),(124,246)),(0,9),(60,116),(10,95),60,B=IDLE,o1=('L',70),amp=.1);out('Hit_Front__b',r,None,Z0)
def a_Hit_Back__a(): r=clipit('Hit_Back__a',('19_05',1,430),((0,168),(9,186),(34,212),(50,228),(84,262),(112,288),(124,296)),(0,7),(46,110),(20,120),60,B=IDLE,o1=('R',50),ov=LEG,amp=.1);out('Hit_Back__a',r,None,Z0)
def a_Hit_Back__b(): r=clipit('Hit_Back__b',('142_02',2,700),((0,282),(18,299),(50,332),(86,370),(120,408),(146,436),(158,450)),(0,20),(96,152),(100,220),290,B=IDLE,o1=('L',100),amp=.1);out('Hit_Back__b',r,None,Z0)
def side(nm,mirror): keys=((0,70),(9,90),(38,128),(58,154),(88,188),(116,216),(128,226));r=clipit(nm,('19_06',60,460),keys,(0,7),(54,116),(10,60),60,B=IDLE,o1=('L' if mirror else 'R',54),mirror=mirror,amp=.2);out(nm,r,None,Z0)
def a_Hit_Left__a(): side('Hit_Left__a',False)
def a_Hit_Right__a(): side('Hit_Right__a',True)
def side2(nm,mirror): keys=((0,150),(9,168),(36,206),(64,240),(92,272),(118,300),(130,312));r=clipit(nm,('19_03',60,560),keys,(0,8),(56,118),(60,110),80,B=IDLE,o1=('R' if not mirror else 'L',60),mirror=mirror,amp=.15);out(nm,r,None,Z0)
def a_Hit_Left__b(): side2('Hit_Left__b',False)
def a_Hit_Right__b(): side2('Hit_Right__b',True)
def a_Stagger_Back__a(): r=clipit('Stagger_Back__a',('76_11',2,500),((0,57),(8,78),(50,128),(104,194),(156,256),(200,306),(236,338),(246,345)),(0,10),(160,236),(440,495),30,B=IDLE,o1=('L',166));out('Stagger_Back__a',r,None,Z0)
def a_Stagger_Back__b(): r=clipit('Stagger_Back__b',('76_03',2,1000),((0,112),(8,126),(40,166),(84,226),(130,282),(176,336),(214,378),(226,390)),(0,9),(150,218),(10,95),60,B=IDLE,o1=('L',160),amp=.05);out('Stagger_Back__b',r,None,Z0)
if __name__=='__main__':
    for k in(sys.argv[1:] if sys.argv[1]!='a' else [x for x in globals() if x.startswith('a_')]): print('##',k,flush=True);globals()[k]()
