"""the capture itself with the timing and place of the clip, for the clips that keep one whole take: CR/ref"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
import re,inspect,ast
import cr_rest,cr_sad
def keysof(fn):
    s=inspect.getsource(fn);return s
T={'Capsule_Rest_Neck':(('137_28',160,760,[(0,232),(60,290),(330,500),(550,700)]),dict(hz=9)),'Capsule_Rest_Mouth':(('40_10',10,760,[(0,70),(700,700)]),dict(hz=9)),'Capsule_Rest_Leg':(('40_10',4540,5240,[(0,4580),(620,5200)]),dict(hz=8)),'Capsule_Rest_Startle':(('79_73',20,600,[(0,48),(16,66),(30,84),(95,134),(165,200),(260,290),(360,372),(519,470)]),dict(hz=14)),'Capsule_Rest_Look_Up':(('40_11',0,760,[(0,20),(200,190),(430,420),(660,650)]),dict(hz=8)),'Capsule_Rest_Hug':(('79_68',60,1120,[(0,92),(110,200),(600,690),(700,800),(819,905)]),dict(hz=9)),'Capsule_Rest_Crouch':(('139_06',40,700,[(0,54),(130,170),(330,345),(440,440),(589,560)]),dict(stand=(2,60),hz=9)),
'Capsule_Sad_Sit_Down':(('114_16',300,900,list(inspect.signature(cr_sad.Sit_Down).parameters['keys'].default)),dict(stand=(10,300),face=335)),'Capsule_Sad_Stand_Up':(('140_09',300,800,list(inspect.signature(cr_sad.Stand_Up).parameters['keys'].default)),dict(stand=(650,800),face=660))}
for k,(a,kw) in T.items():
    m=cap(*a,**kw);t=gp_lib.take(a[0],a[1],a[2],kw.get('stand') or(a[1],a[2]),face=a[1] if kw.get('face') is None else kw['face'],hz=kw.get('hz',10));x=curve([(c,q-a[1]) for c,q in a[3]],m['n']);G,P,_=load(k);J={j:sample(v,x) for j,v in t['J'].items()};sh=gf((P-m['P'])*[1,1,0],30,axis=0,mode='nearest');z=min(np.percentile(J['Ltoe'][:,2],4),np.percentile(J['Rtoe'][:,2],4));R={j:sample(v,x) for j,v in t['R'].items()}
    np.savez(CR+f'ref/{k}.npz',**{'ref_'+j:(v+sh-[0,0,z-.03]).astype(np.float32) for j,v in J.items()},**{'refR_'+j:R[j].astype(np.float32) for j in('hips','sp3','head')});print('ref',k,len(G),m['n'])
