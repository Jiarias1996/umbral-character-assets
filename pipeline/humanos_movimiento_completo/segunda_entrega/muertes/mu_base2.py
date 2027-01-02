"""second and third ways of lying and getting up, on humano 01 (same solver as the first ones)"""
from mu_base import *
gb.ST='/home/claude/work/V2/muertes/src/pose/'
SPN=('Hips','UpperChest','Chest','Head');ARMS=[F+b for F in full.values() for b in('Hand','LowerArm')]
def pose(nm,src,f,stand,parts,ov=(),mirror=False,hz=6):
    t=take(src,max(f-40,2),f+60,stand,face=(stand[0]+stand[1])//2,mirror=mirror,hz=hz);k=min(f-max(f-40,2),f-2);n=61;G=np.repeat(t['G'][k:k+1],n,0);P=np.repeat(t['P'][k:k+1],n,0);J={a:np.repeat(v[k:k+1],n,0) for a,v in t['J'].items()};P=P-P[0]*[1,1,0]+OFFI;c=contacts(J);G=helpers(overlay(G,ov)) if ov else G
    for b in parts: c[:,K[b]]=1
    G,_=unclip(G,FK(G,P,P*0),lock=0);G,H=full_solve(G,P,c,fing=fingers(c*.6),pin0=0,pin1=0,rounds=(16,8,8));report(nm,G,H,c);gb.pose_save(nm,G[30],H[30,1])
PO=lambda nm:gb.pose_load(nm)
def mir(nm,to):
    """mirror image of a pose"""
    G,P=PO(nm);M=np.diag([-1,1,1.]);Dw=G@tr(RR);o=np.empty_like(G)
    for i,b in enumerate(N):
        s='Right'+b[4:] if b.startswith('Left') else 'Left'+b[5:] if b.startswith('Right') else 'WeaponSocket_R' if b.endswith('_L') else 'WeaponSocket_L' if b.endswith('_R') else b;o[i]=M@Dw[I[s]]@M@RR[i]
    L=LOC(o[None])[0]
    for i in FING: L[i]=IL[i]
    G2=helpers(GLO(L[None]));P2=P*[-1,1,1];P2[:2]=OFFI[:2];gb.pose_save(to,G2[0],P2)
# ---- on the back
def g_a():     # the first ones, mirrored
    mir('DB','DBm');n=1;A=PO('DBm')
    def cf(f,c,cs): w=(1-smooth5((f-62)/12))[:,None];cs[:,FEET]*=1-w;cs[:,[K['LeftHand'],K['RightHand'],K['LeftLowerArm'],K['RightLowerArm']]]*=1-w
    r=clipit('GetUp_Back__am',('140_08',2,720),((0,118),(70,205),(190,360),(330,545),(396,622),(440,655)),(0,78),(366,438),(660,800),660,A=A,B=IDLE,align='hips',cf=cf,mirror=True,ov=[('armL','y',[(0,0),(54,0),(78,-16),(100,-16),(130,0),(440,0)])]);out('GetUp_Back__am',r,A[1]*[1,1,0],Z0)
def g_am2(): gb.down_idle('Down_Back_Idle__am',PO('DBm'),('113_08',860,1700),(5,40),gb.BR,[('torso','x',-1.5),('head','x',1.3),('armL','z',.8),('armR','z',-.8)])
def g_b1(): pose('DB_b','140_03',62,(760,815),SPN+('LeftHand','RightHand','RightLowerArm','RightUpperLeg','LeftFoot','RightFoot','RightLowerLeg'))
def g_b2(): gb.down_idle('Down_Back_Idle__b',PO('DB_b'),('113_08',860,1700),(5,40),gb.BR,[('torso','x',-1.5),('head','x',1.3)])
def g_b3():
    A=PO('DB_b');r=clipit('GetUp_Back__b',('140_03',2,830),((0,112),(60,190),(190,360),(300,500),(380,620),(430,680),(468,716)),(0,70),(388,466),(760,815),780,A=A,B=IDLE,align='hips');out('GetUp_Back__b',r,A[1]*[1,1,0],Z0)
def g_c1(): pose('DB_c','139_18',62,(600,760),('Hips','Chest','UpperChest','Head','LeftHand','LeftLowerArm','RightHand','LeftUpperLeg','LeftLowerLeg','LeftFoot','RightFoot'))
def g_c2(): gb.down_idle('Down_Back_Idle__c',PO('DB_c'),('113_08',860,1700),(5,40),gb.BR,[('torso','x',-1.5),('head','x',1.3)])
def g_c3():
    A=PO('DB_c');r=clipit('GetUp_Back__c',('139_18',2,840),((0,70),(60,140),(170,290),(270,420),(330,490),(390,550),(430,590)),(0,70),(352,428),(600,760),650,A=A,B=IDLE,align='hips');out('GetUp_Back__c',r,A[1]*[1,1,0],Z0)
# ---- face down
FRN=('Hips','UpperChest','Chest','Head','LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftUpperLeg','RightUpperLeg','LeftLowerLeg','RightLowerLeg','LeftToes','RightToes')
def g_d1(): pose('DF_b','139_16',130,(500,640),FRN)
def g_d2(): gb.down_idle('Down_Front_Idle__b',PO('DF_b'),('114_02',2,620),(1350,1600),gb.BR,[('torso','x',-1.3),('head','x',1.1)])
def g_d3():
    A=PO('DF_b');r=clipit('GetUp_Front__b',('139_16',2,650),((0,186),(56,235),(120,300),(184,360),(250,424),(312,486)),(0,60),(238,310),(500,640),560,A=A,B=IDLE,align='hips');out('GetUp_Front__b',r,A[1]*[1,1,0],Z0)
def g_e1(): pose('DF_c','139_17',140,(620,710),FRN)
def g_e2(): gb.down_idle('Down_Front_Idle__c',PO('DF_c'),('114_02',2,620),(1350,1600),gb.BR,[('torso','x',-1.3),('head','x',1.1)])
def g_e3():
    A=PO('DF_c');r=clipit('GetUp_Front__c',('139_17',2,715),((0,212),(60,270),(170,390),(280,500),(350,580),(414,650)),(0,60),(338,412),(620,710),660,A=A,B=IDLE,align='hips');out('GetUp_Front__c',r,A[1]*[1,1,0],Z0)
def g_f1(): mir('DF','DFm');gb.down_idle('Down_Front_Idle__am',PO('DFm'),('114_02',2,620),(1350,1600),gb.BR,[('torso','x',-1.3),('head','x',1.1),('armL','z',-.7),('armR','z',.7)])
def g_f2():
    A=PO('DFm');r=clipit('GetUp_Front__am',('140_01',2,700),((0,112),(90,215),(170,310),(330,505),(390,580),(440,625)),(0,60),(350,438),(640,780),640,A=A,B=IDLE,align='hips',mirror=True);out('GetUp_Front__am',r,A[1]*[1,1,0],Z0)
if __name__=='__main__':
    for k in(sys.argv[1:] or [x for x in list(globals()) if x.startswith('g_')]):
        print('##',k,flush=True)
        try: globals()[k]()
        except Exception as e: import traceback;traceback.print_exc()
