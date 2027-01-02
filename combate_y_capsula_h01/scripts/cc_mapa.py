"""words of the agents -> facial expression. track(): face curves at 60 fps for a body clip from its `cara` segments; the ends match the face of the pose the clip comes from and goes to, so the joins do not jump."""
import json,re,numpy as np
CL=json.load(open('/home/claude/work/EXC/clips.json'));C=CL['clips'];FN=CL['formas'];LOOP={k for k,v in C.items() if v['loop']}
RULES=[   # first match wins: regex, expression, weight, eyes (None, 'cerrados', (yaw,pitch))
 (r'sobresalto','Face_Fear',1.15,None),(r'grito|auxilio','Face_Despair',1.,None),(r'llanto o grito','Face_Cry',1.,None),
 (r'llanto contenido|húmedos|sorbe','Face_Anguish',.9,None),(r'llanto','Face_Cry',1.,None),
 (r'ojos cerrados bajo|ojos cerrados contra|cerrados, rendic','Face_Sad',1.,'cerrados'),(r'apretados, dientes|angustia fuerte','Face_Cry',.8,'cerrados'),(r'desesperación, ojos cerrados','Face_Cry',.9,'cerrados'),(r'cerrados, tensión','Face_Anguish',.9,'cerrados'),
 (r'suspir.*cerrados|cerrados, aire|cierra los ojos|mareo','Face_Sad',.8,'cerrados'),
 (r'ojos apretados','Face_Cry',.8,'cerrados'),(r'susto','Face_Fear',1.1,None),(r'p[áa]nico','Face_Fear',1.15,None),(r'amenaza|bronca|dientes','Face_Pain',.45,None),(r'dolor|molestia|asco','Face_Pain',.6,None),
 (r'esfuerzo máximo','Face_Effort',1.15,None),(r'esfuerzo leve|afloja','Face_Effort',.5,None),(r'esfuerzo|decisión','Face_Effort',1.,None),
 (r'súplica|esperanza','Face_Anguish',.75,(0,-9)),(r'desesperación contenida|desesperación','Face_Anguish',1.,None),(r'angustia leve','Face_Sad',.95,None),(r'angustia','Face_Anguish',.95,None),
 (r'resignación|mirada perdida|ausente|nada: |se apaga|neutra, cansada|piensa|párpados pesados','Face_Resigned',1.,None),(r'tristeza|cansancio|alivio|suspiro|frustrac','Face_Sad',.95,None),
 (r'ansiedad|inquietud|impaciencia|preocup|duda|concentrac|concentrada|tensa|boca cerrada','Face_Anxious',1.,None),(r'escucha|ojos abiertos|busca|mira','Face_Fear',.5,None),
 (r'miedo fuerte','Face_Fear',1.,None),(r'miedo leve|miedo contenido','Face_Fear',.5,None),(r'miedo|alarma','Face_Fear',.85,None),(r'alerta|respira','Face_Alert',1.,None),(r'suelta el aire|toma aire|entreabierta','Face_Alert',.7,None),(r'neutra','Face_Neutral',1.,None)]
def look(t):   # extra turn of the eyes said in words
    y=p=0
    if 'izquierda' in t: y=13
    if 'derecha' in t: y=-13
    if 'mira atrás' in t or 'otro lado' in t: y=-16
    if 'arriba' in t and 'cejas arriba' not in t: p=-13
    if 'piso' in t: p=8
    if 'a la mano' in t: p=12
    return np.array([y,p],float)
def rule(t):
    for r,c,w,e in RULES:
        if re.search(r,t): return c,w,e
    raise KeyError(t)
A={}
def arr(c):
    if c not in A:
        q=C[c];n=len(q['tiempos_s']);W=np.zeros((n,len(FN)))
        for k,v in q['formas'].items(): W[:,FN.index(k)]=v
        A[c]=(W,np.stack([np.array(q['ojos'][s]) for s in'LR'],1) if q['ojos'] else np.zeros((n,2,2)))
    return A[c]
SQ=[FN.index('Squint_L'),FN.index('Squint_R')];BL=[FN.index('Blink_L'),FN.index('Blink_R')];OPEN=[FN.index(k) for k in('Eye_Wide_L','Eye_Wide_R','Lids_Up')]
BASE={'Idle':('Face_Neutral',0.),'Capsule_Desp_Idle':('Face_Fear',.85),'Capsule_Sad_Sit_Idle':('Face_Resigned',1.),'Capsule_Sad_Sit_Glass_Idle':('Face_Resigned',1.),'Capsule_Sad_Stand_Idle':('Face_Resigned',1.),'Capsule_Rest_Idle':('Face_Anxious',1.)}
BASE.update({k:('Face_Resigned',1.) for k in('Capsule_Sad_Pace_L','Capsule_Sad_Pace_R','Capsule_Sad_Pace_Line')});BASE.update({k:('Face_Anxious',1.) for k in('Capsule_Rest_Pace','Capsule_Rest_Pace_Tight')});BASE.update(Fight_Idle=('Face_Alert',1.),Knife_Idle=('Face_Alert',1.))
def pose0(b): c,w=BASE[b];W,E=arr(c);return W[0]*w,E[0]*w
sm=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1))
def track(dur,seg,a=None,b=None,loop=False,fade=.28):
    """dur seconds; seg [[s,text],...]; a,b base clips at the ends (None: whatever the segments say)"""
    n=int(round(dur*60))+1;t=np.arange(n)/60.;W=np.zeros((n,len(FN)));E=np.zeros((n,2,2));first=True;seg=sorted(seg,key=lambda x:x[0])
    for q,(s,tx) in enumerate(seg):
        c,w,e=rule(tx);w0,e0=arr(c);m=len(w0)-1;i=np.round((t-s)*60).astype(int);off=(q*97)%max(m,1) if c in LOOP and not(loop and q==0) and not(a and q==0 and c==BASE[a][0]) else 0;i=(i+off)%m if c in LOOP else np.clip(i,0,m);x=w0[i]*w;y=e0[i]*w+look(tx)
        x=np.minimum(x,1.)
        if isinstance(e,tuple): y=y+np.array(e)
        if e=='cerrados':
            x=x.copy();x[:,BL]=1.;x[:,OPEN]=0;x[:,SQ]=0
        f=.10 if re.search('sobresalto|grito corto',tx) else .18 if re.search('grito|esfuerzo|dolor',tx) else fade if c not in('Face_Resigned','Face_Sad') else .55;u=sm((t-s+ (f*.35 if q else 0))/f)[:,None] if not first else np.ones((n,1));W=W*(1-u)+x*u;E=E*(1-u[...,None])+y*u[...,None];first=False
    # ends
    if loop: a0=(W[0].copy(),E[0].copy());b0=a0
    else: a0=pose0(a) if a else None;b0=pose0(b) if b else None
    if loop and a: a0=b0=pose0(a)
    for p,tt in((a0,t),(b0,t[-1]-t)):
        if p is None: continue
        u=sm(tt/min(.45,dur/3))[:,None];W=p[0]*(1-u)+W*u;E=p[1]*(1-u[...,None])+E*u[...,None]
    return np.clip(W,0,1),E
if __name__=='__main__':
    S=set()
    for d in('P2','KN','CD','CR'):
        e=json.load(open(f'/home/claude/work/{d}/eventos.json'))
        def w(o):
            if isinstance(o,dict):
                for k,v in o.items():
                    if k=='cara':
                        for s in v: S.add(s[1] if isinstance(s,list) else str(s))
                    else: w(v)
        w(e)
    bad=[]
    for s in sorted(S):
        try: r=rule(s);print(f'{s[:48]:50s}',r[0][5:],r[1],r[2] or '',look(s) if look(s).any() else '')
        except KeyError: bad.append(s)
    print('SIN REGLA',bad)
