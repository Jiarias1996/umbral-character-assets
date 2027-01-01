"""table of exits and entries for the engine, measured on the clips. rs_puntos.py out.json"""
import sys,os,glob,json,re;_v=sys.argv[1:];sys.argv=['x','a','b'];sys.path.insert(0,'/home/claude/scripts')
import rs_chk as K;from rs_chk import *
OLD='/home/claude/work/P/cmp/';NEW='/home/claude/work/RS/cmp/';F={**{os.path.basename(f)[:-4]:f for f in sorted(glob.glob(OLD+'*.npz'))},**{os.path.basename(f)[:-4]:f for f in sorted(glob.glob(NEW+'*.npz'))}};CY=['Idle','Walk','Run','Strafe_Left','Strafe_Right','Stealth']
def ends2(k):
    if k in('Turn_Left_90','Turn_Right_90','Turn_Left_180','Turn_Right_180'): return('Idle',0),('Idle',0)
    if k=='Walk_Start': return('Idle',0),('Walk',0)
    if k=='Run_Start': return('Idle',0),('Run',0)
    b,t=(k.rsplit('_',1)+[''])[:2] if re.search('_[RL][12]$',k) else (k,'R1');t=t or 'R1'
    if b.startswith('Walk_Turn'): return('Walk',EX[t]),('Walk',EX[t])
    if b.startswith('Walk_Stop'): return('Walk',EX[t]),('Idle',0)
    if b.startswith('Run_Stop'): return('Run',RX[t]),('Idle',0)
    if b=='Run_To_Walk': return('Run',RX[t]),('Walk',0 if t[0]=='R' else 60)
    if b=='Walk_To_Run': return('Walk',EX[t]),('Run',0 if t[0]=='R' else 46)
    return K.ends(k)
FOOT={('Walk',0):'derecho',('Walk',60):'izquierdo',('Walk',126):'derecho',('Walk',192):'izquierdo',('Run',0):'derecho',('Run',46):'izquierdo'}
KEY=[N.index(x) for x in('Hips','Spine','UpperChest','Head','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot','LeftToes','RightToes')]
def diff(d,i,a,f):
    G,H=d['G'],d['H'];y=float(d['yaw'][i]-d['yaw'][0]) if 'yaw' in d.files else 0.;Z=Zr(-y);B=pose(a,f);h=(H[i]-H[i,0])@Z.T;o=h[1]-B[1][1];e=np.linalg.norm((h-h[1])-(B[1]-B[1][1]),axis=1)[KEY].max();return e*1000,np.linalg.norm(o[:2])*100
tr=[];fr={};r3=lambda f:round(f/120,4)
for k,f in F.items():
    if k in CY: continue
    d=np.load(f);G,H=d['G'],d['H'];n=len(G)-1;(a,fa),(b,fb)=ends2(k)
    # exact ends, checked here on the files
    y=float(d['yaw'][-1]-d['yaw'][0]) if 'yaw' in d.files else 0.;Z=Zr(-y);A,B=pose(a,fa),pose(b,fb);e0=np.abs((H[0]-H[0,0]-A[1]))[1:].max()*1000;e1=np.abs((H[-1]-H[-1,0])@Z.T-B[1])[1:].max()*1000;assert max(e0,e1)<.05,(k,e0,e1)
    tr.append(dict(desde=a,salida_s='cualquiera' if a=='Idle' else r3(fa),a=k,entrada_s=0.,pie=None if a=='Idle' else FOOT[a,fa],cruce_s=.15 if a=='Idle' else 0.,tipo='pies iguales en todo el ciclo' if a=='Idle' else 'exacto'))
    tr.append(dict(desde=k,salida_s=r3(n),a=b,entrada_s=r3(fb),pie=None if b=='Idle' else FOOT[b,fb],cruce_s=0.,tipo='exacto'))
    if b=='Idle':
        q=[N.index(x) for x in('LeftFoot','RightFoot','LeftToes','RightToes')];m=(np.linalg.norm(H[:,q]-H[-1,q],axis=2).max(1)<.006);i=n
        while i>0 and m[i-1]: i-=1
        e,o=diff(d,i,'Idle',0);fr[k]=dict(libre_desde_s=r3(i),de_s=r3(n),cruce_s=.3,diferencia_de_pose_cm=round(e/10,1))
    else:
        L=261 if b=='Walk' else 90;tc=(d['Yc'] if 'Yc' in d.files else d['Y']);wc=d['wc'] if 'wc' in d.files else d['w'];P=[]
        ex=[x for x in((0,60,126,192) if b=='Walk' else(0,46))]
        for c in(-1,0,1,2):
            for x in ex:
                t=x+c*L
                if not(tc[len(tc)//3]<t<tc[-1]-1): continue
                i=int(np.argmin(np.abs(tc-t)[len(tc)//3:]))+len(tc)//3
                if i>=n: continue
                e,o=diff(d,i,b,x)
                if e<90: P.append(dict(en_s=r3(i),equivale_a=b,cuadro_s=r3(x),pie=FOOT[b,x],diferencia_de_pose_cm=round(e/10,1),corrimiento_cm=round(float(o),1),cruce_s=.1 if e<20 else .15 if e<45 else .2))
        if P: fr[k]=dict(pases_anticipados=P,de_s=r3(n))
IH=np.load(OLD+'Idle.npz');q=IH['H'];ft=[N.index(x) for x in('LeftFoot','RightFoot')];print('quieto: pies se mueven mm',np.abs(q[:,ft]-q[0,ft]).max()*1000,'cabeza cm',np.linalg.norm(q[:,N.index('Head')]-q[0,N.index('Head')],axis=1).max()*100,'cadera cm',np.linalg.norm(q[:,1]-q[0,1],axis=1).max()*100)
waits={'Walk':[0,60,126,192,261],'Run':[0,46,90]}
json.dump(dict(notas=dict(tiempos='segundos dentro de cada clip, a velocidad 1; los clips en GLB van a 60 cuadros por segundo',pie='el pie que apoya justo despues de la salida',exacto='la pose coincide (menos de 0,05 mm): se corta sin cruce',con_armas='la misma tabla vale con el prefijo Pistol_Low_, Shotgun_Low_ y, menos en lo que corre, Pistol_Aim_ y Shotgun_Aim_',ciclos={'Walk':2.175,'Run':.75,'Idle':r3(len(q)-1)}),salidas_por_ciclo={k:dict(cuadros_s=[r3(x) for x in v[:-1]],espera_maxima_s=r3(max(np.diff(v)))) for k,v in waits.items()},transiciones=tr,durante_el_clip=fr),open(_v[0],'w'),indent=1,ensure_ascii=False)
print(len(tr),'transiciones');[print(k,json.dumps(v,ensure_ascii=False)[:420]) for k,v in fr.items()]
