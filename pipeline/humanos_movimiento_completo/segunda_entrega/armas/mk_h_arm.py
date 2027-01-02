s=open('/home/claude/scripts/h_arm.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60];s=s.replace(a,b)
r("pg=pe;w2=ss((.30-dl)/.14)","""w2=np.clip(sm.v(ss((.30-dl)/.14)),0,1);w1=np.clip(sm.v(np.maximum(w1,w2)),0,1)
        we=ss((zr[:,2]+.17)/.24)[:,None];ps=Mt+mv(Du,zr*np.array([1,rf,1.]));pg=ps*(1-we)+pe*we   # up: in front of his own eye; down: where she held it against her chest""")
r("pg=bt-mc(R,lop);w2=ss((.34-dl)/.14)","pg=bt-mc(R,lop);w2=np.clip(sm.v(ss((.36-dl)/.20)),0,1)")
open('/home/claude/work/V2/armas/sc/ar_h_arm.py','w').write(s)
