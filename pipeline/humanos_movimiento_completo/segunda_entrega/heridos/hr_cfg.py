"""retarget settings of the wounded takes -> V2/heridos/w/NAME.json.   hr_cfg.py"""
import json,os,copy,sys
B='/home/claude/work/V2/heridos/';O=B+'w/';os.makedirs(O,exist_ok=True);C='/home/claude/mocap/cmu/';X=B+'100style/'
T=json.load(open('/home/claude/work/TR/src/iw.json'));T.pop('ref_vals');REF=json.load(open('/home/claude/work/TR/src/ref.json'))
if os.path.exists(O+'ref.json'): REF.update(json.load(open(O+'ref.json')))
def mk(n,src,f0,L,ref,leg={},trunk=None,**k):
    c=copy.deepcopy(T);c.update(src=(C if src[0].isdigit() else X)+src+'.bvh',f0=f0,L=L,**k);c['leg'].update({'min_stance':.2,**leg})
    if trunk: c['trunk']=dict(zip(('hips','tho','neck','head'),trunk))
    if isinstance(ref,list): c['ref']=ref
    else: c['ref_vals']=REF[ref]
    json.dump(c,open(O+n+'.json','w'),indent=1)
st=dict(still=1,facing=1)
DR={'min_clear':.002,'min_stance':.2};RU={'min_stance':.18}
WALK={ # name: take, first frame, length, neutral of that person, which leg is bad
'limpR1':('91_24',947,436,'n91'),'limpR2':('91_24',1411,460,'n91'),'dragR1':('91_25',2007,488,'n91',DR),'dragR2':('91_25',815,344,'n91',DR),
'kneeL1':('142_12',2119,324,'n142'),'kneeL2':('142_12',779,336,'n142'),'hobR1':('17_05',67,324,'n17'),'limpR3':('91_24',2735,408,'n91'),
'gut1':('77_24',139,152,'n77',{'min_stance':.16}),'gut2':('77_22',1191,160,'n77',{'min_stance':.16}),'gut3':('77_23',515,156,'n77',{'min_stance':.16}),'stom':('91_26',1351,168,'n91'),
'old1':('137_33',327,296,'n137'),'old2':('142_07',811,252,'n142'),'old3':('Old_FW',3435,212,'n100'),
'xlimpL':('LimpLeft_FW',691,216,'n100'),'xlimpL2':('LimpLeft_FW',4881,154,'n100'),'xlimpR':('LimpRight_FW',542,196,'n100'),'xlimpR2':('LimpRight_FW',4530,158,'n100'),
'xdragL':('DragLeftLeg_FW',711,140,'n100',DR),'xdragL2':('DragLeftLeg_FW',5013,156,'n100',DR),'xdragR':('DragRightLeg_FW',3125,186,'n100',DR),'xdragR2':('DragRightLeg_FW',4363,192,'n100',DR),
'xzom':('Zombie_FW',810,192,'n100',DR),'xdep':('Depressed_FW',699,188,'n100'),'xdrunk':('Drunk_FW',1995,154,'n100'),
'rlimpR':('LimpRight_FR',4219,92,'n100',RU),'rlimpR2':('LimpRight_FR',493,94,'n100',RU),'rlimpL':('LimpLeft_FR',2509,82,'n100',RU),'rdragL':('DragLeftLeg_FR',3113,84,'n100',RU),'rdragL2':('DragLeftLeg_FR',495,82,'n100',RU),'rdragR':('DragRightLeg_FR',3388,90,'n100',RU),'rold':('Old_FR',790,138,'n100',RU)}
# who uses what.  (take, mirrored)
INJ={'01':('limpR1',0),'02':('hobR1',1),'03':('gut3',0),'04':('dragR2',1),'05':('old2',0),'06':('limpR2',0),'07':('kneeL1',0),'08':('xdep',0),'09':('old1',0),'10':('stom',1),'11':('dragR1',0),'12':('old3',0),'13':('gut1',1),'14':('limpR3',1)}
LIMP={'01':('xdragR',0),'02':('kneeL2',0),'03':('limpR2',1),'04':('xdragL',0),'05':('xdragL2',1),'06':('kneeL1',1),'07':('xlimpL',0),'08':('dragR1',0),'09':('xlimpR2',0),'10':('xdragR2',0),'11':('hobR1',1),'12':('limpR1',1),'13':('limpR3',0),'14':('dragR2',1)}
WALK.update({'rdragL3':('DragLeftLeg_FR',2739,84,'n100',RU),'rdragL4':('DragLeftLeg_FR',2321,88,'n100',RU),'rdragR2':('DragRightLeg_FR',2754,86,'n100',RU),'rdragR3':('DragRightLeg_FR',3642,92,'n100',RU)})
RUN={'01':('rlimpR',0),'02':('rdragL2',0),'03':('rlimpL',0),'04':('rdragL',0),'05':('rdragR',0),'06':('rdragL4',1),'07':('rlimpR2',1),'08':('rdragR2',0),'09':('rlimpR2',0),'10':('rlimpL',1),'11':('rdragL3',0),'12':('rdragR3',1),'13':('rdragL2',1),'14':('rlimpR',1)}
BADLEG=lambda t,m:(lambda s:{'L':'R','R':'L'}[s] if m else s)({'hobR1':'R','gut1':'R','gut2':'R','gut3':'R','stom':'R','old1':'L','old2':'L','old3':'R','xdep':'R','xdrunk':'L'}.get(t) or next(c for c in t.replace('xdrag','').replace('rdrag','').replace('limp','').replace('knee','').replace('drag','').replace('hob','') if c in'LR'))
key=lambda t,m:t+('_m' if m else '')
WID={'limpR1':.225,'limpR2':.235,'limpR3':.19,'kneeL1':.19,'kneeL2':.2,'gut3':.185,'gut1':.17,'rlimpL':.19}   # how far apart the feet walk, so that her boots do not touch (the capture's own variation is kept)
if __name__=='__main__':
    for k,v in WALK.items():
        for m in(0,1):
            if (k,m) not in set(INJ.values())|set(LIMP.values())|set(RUN.values()): continue
            r=copy.deepcopy(REF[v[3]]);r=[[0,-x[1],x[2]] for x in r] if m else r;REF['_']=r
            mk(key(k,m),v[0],v[1],v[2],'_',{**(v[4] if len(v)>4 else {}),**({'width':WID[k]} if k in WID else {})},cyc_heading=1,floor_fix=7,hz=8,**({'mirror':1} if m else {}))
