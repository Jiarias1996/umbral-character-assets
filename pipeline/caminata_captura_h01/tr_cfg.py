"""writes the retarget settings of every take of this batch into TR/src"""
import json,os,copy
T=json.load(open('/home/claude/work/BK/bss.json'));O='/home/claude/work/TR/src/';os.makedirs(O,exist_ok=True);C='/home/claude/mocap/cmu/';X='/home/claude/work/TR/100style/'
for k in('a','b','aux','aux_env','back','facing','floor_fix'): T.pop(k,None)
T['leg'].update(json.load(open('/home/claude/work/id.json'))['leg'])
REF=json.load(open(O+'ref.json')) if os.path.exists(O+'ref.json') else {}
AFW=dict(src='/home/claude/mocap/100style/Neutral_FW.bvh',a=529,b=714)
W=dict(json.load(open('/home/claude/work/c0702.json'))['leg']);S=json.load(open('/home/claude/work/ss.json'))['leg']
def mk(n,src,f0,L,leg=None,trunk=None,ref=None,**k):
    c=copy.deepcopy(T);c.update(src=src,f0=f0,L=L,**k);c['leg'].update(leg or {})
    if trunk: c['trunk']=dict(zip(('hips','tho','neck','head'),trunk))
    if isinstance(ref,list): c['ref']=ref
    elif ref in REF: c['ref_vals']=REF[ref]
    json.dump(c,open(O+n+'.json','w'),indent=1)
st=dict(still=1,facing=1)
mk('n77',C+'77_34.bvh',2,70,ref=[0,70],**st);mk('n79',C+'79_73.bvh',2,40,ref=[0,40],**st);mk('n142',C+'142_17.bvh',5,300,ref=[0,300],**st);mk('n100','/home/claude/mocap/100style/Neutral_ID.bvh',0,300,ref=[0,300],a=560,b=1000,**st);mk('n91',C+'91_01.bvh',5,100,ref=[0,5000],**st);mk('n76',C+'76_04.bvh',2,38,ref=[0,38],**st)
# standing takes, whole
mk('scared',C+'79_73.bvh',4,870,ref='n79',hz=7,**st);mk('look',C+'77_04.bvh',4,470,ref='n77',hz=7,**st);mk('alert',C+'77_01.bvh',60,1020,ref='n77',hz=7,**st);mk('cower',C+'77_09.bvh',500,470,ref='n77',hz=8,**st);mk('guard',C+'76_04.bvh',4,408,ref='n76',hz=8,**st);mk('hurt0',C+'91_26.bvh',4,284,ref='n91',hz=7,**st)
mk('al1',C+'77_34.bvh',392,290,ref='n77',hz=7,**st);mk('al2',C+'77_34.bvh',880,236,ref='n77',hz=7,**st);mk('al3',C+'140_06.bvh',2500,1000,ref='n140',hz=7,**st);mk('n140',C+'140_06.bvh',5,120,ref=[0,140],**st)
mk('al4',C+'140_06.bvh',1066,446,ref='n140',hz=7,**st);mk('al5',C+'140_06.bvh',1664,530,ref='n140',hz=7,**st);mk('hurt9',C+'91_26.bvh',1960,118,ref='n91',hz=7,**st)
# walking takes
V=dict(W);V.pop('clear',None);V.update(vthr=.35,width=.15,knee_bias=-4,heel_lift=3)
cw=dict(cyc_heading=1,floor_fix=7)
mk('iw',C+'91_26.bvh',555,312,leg=V,ref='n91',hz=8,aux=AFW,**cw);mk('sw',C+'142_17.bvh',1123,548,leg=V,ref='n142',hz=8,aux=AFW,**cw);mk('sw2',C+'91_32.bvh',871,304,leg=V,ref='n91',hz=8,aux=AFW,**cw)
mk('lr',X+'LimpRight_FR.bvh',493,94,leg=V,ref='n100',hz=8,aux=AFW,**cw)
mk('iwa',C+'91_26.bvh',200,670,leg=V,ref='n91',hz=8,aux=AFW,floor_fix=7,open=1,open_heading=[420,860])
R=json.load(open('/home/claude/work/r0907.json'));RL=dict(R['leg'])
mk('fr',X+'Followed_FR.bvh',600,84,leg=RL,ref='n100',hz=9,aux=R['aux'],cyc_heading=1)
c=json.load(open(O+'fr.json'));c['trunk']=dict(hips=0,tho=5,neck=6,head=2);json.dump(c,open(O+'fr.json','w'),indent=1)
c=json.load(open(O+'lr.json'));c['leg']['min_stance']=.18;json.dump(c,open(O+'lr.json','w'),indent=1)
