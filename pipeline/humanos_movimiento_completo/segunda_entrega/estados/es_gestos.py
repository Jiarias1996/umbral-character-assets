"""gestos de quieto: de donde sale cada uno. Cada tramo: (toma,a,b) a 120 Hz; varios tramos se empalman con una mezcla de x cuadros en una pose parecida"""
import sys;sys.path.insert(0,'/home/claude/work/V2/estados/scr')
from es_cap import *
def une(L,x=40):
    o=L[0]
    for b in L[1:]:
        n=o['n'];k=np.arange(x);m=mix(cut(o,n-x,n),cut(b,0,x),ss(k/(x-1)));o=cat(cut(o,0,n-x),m,cut(b,x,b['n']))
    return o
def T(t,*tr,ref=(0,60),e=(60,70),x=40,**k): return dict(t=t,tr=tr,ref=ref,e=e,x=x,k=k)
NE=("Neutral_ID",1200,2400)
GE=dict(
 reloj=T('40_10',(560,800),ref=(20,200)),
 boton=T('79_24',(380,735),ref=(0,110)),
 cierre=T('79_23',(425,728),ref=(0,110)),
 menton=T('79_83',(80,430),(1000,1190),ref=(1120,1195)),
 pelo=T('79_84',(50,350),(640,874),ref=(0,60),x=66),
 frio=T('79_68',(90,470),(940,1178),ref=(0,90)),
 frio2=T('80_42',(90,480),(1000,1230),ref=(0,90)),
 cara=T('79_71',(82,400),ref=(0,80),e=(50,90)),
 nuca=T('79_71',(480,960),ref=(0,80),e=(80,70)),
 bolsillo=T('80_06',(75,330),(730,920),ref=(0,70)),
 mosca=T('79_88',(70,440),(725,900),ref=(0,60),x=70),
 hombros=T('141_21',(20,270),ref=(150,268),e=(30,60)),
 hombros2=T('113_16',(70,330),ref=(0,60)),
 bostezo=T('143_30',(10,367),ref=(0,30)),
 estira=T('113_23',(60,860),ref=(880,1000),rate=1.15),
 estira2=T('111_32',(0,640),ref=(600,740)),
 cuello=T("42_01",(0,215),ref=(0,40),rate=.8),
 explica=T('18_08',(1130,1600),ref=(300,1100)),
 habla=T('19_08',(10,420),ref=(0,40)),
 senala=T('80_14',(120,560),(1620,1730),ref=(0,120)),
 senala2=T('80_47',(77,400),(860,1000),ref=(0,77)),
 jarras=T('137_28',(1990,2760),ref=(0,180)),
 jarras2=T('111_28',(330,800),ref=(0,300)),
 cruzados=T("ArmsFolded_ID",(1000,1500),ref=(1000,1500),e=(100,90),aref=NE),
 atras=T("ArmsBehindBack_ID",(1300,1800),ref=(1300,1800),e=(100,90),aref=NE),
 panza=T('111_28',(1000,1660),ref=(0,300)),
 puno=T('137_41',(1120,1800),ref=(500,1000)),
 nervio=T('137_28',(250,620),ref=(0,180)),
 lava=T('79_90',(60,300),(1000,1250),ref=(0,60)),
 ojos=T('80_45',(60,420),(1420,1600),ref=(0,60)),
 discute=T('80_48',(590,1060),ref=(0,80),hz=5),
 enojo=T('79_74',(140,600),ref=(0,130)),
 manga=T("137_15",(600,1300),ref=(0,280),gain=.6),
 cabello=T('137_23',(1990,2700),ref=(0,180)),
 cintura=T('137_19',(1620,2420),ref=(20,150)),
 lumbar=T('137_32',(950,1560),ref=(700,900)),
 lumbar2=T("137_32",(1560,2100),ref=(1400,1560),gain=.6),
 otea=T('139_26',(10,636),ref=(0,30),e=(50,60),gain=.9),
 gira=T('139_27',(10,722),ref=(0,30),e=(50,60),gain=.85,hz=5,rate=.92),
 espera=T('40_11',(140,525),ref=(20,140),e=(60,70)),
 gorra=T('79_28',(60,370),ref=(0,80)),
)
def crudo(n,**kk):
    g=GE[n];k={**g['k'],**kk};e=k.pop('e',g['e']);k.setdefault('lim',(.09,.05));L=[cap(g['t'],a,b,g['ref'],**k) for a,b in g['tr']];return ends(une(L,g['x']),*e)
if __name__=='__main__':
    from es_ver import tira
    ns=sys.argv[2].split(',');F=[]
    for n in ns:
        a=crudo(n);G,H,o=finish(a);F.append(('01',dict(G=G,H=H),n,'fs'))
    tira(sys.argv[1],F,13,76,140)
