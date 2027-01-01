"""latency of every transition: how long after leaving the loop something visible happens and how long until the effect.
rs_lat.py out.json dir[,dir2] clip=FROM@frame[/wait_frames] ..."""
import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');import os;os.environ.setdefault('W_','/home/claude/work/P/')
from compose import *
def yaw(R,b): f=np.einsum('nij,kj,k->ni',R,RR[I[b]],np.array([0,-1.,0]));return np.degrees(np.unwrap(np.arctan2(f[:,0],-f[:,1])))
def sig(G,H):
    p=H[:,I['Hips'],:2];e=np.r_[2*p[:1]-p[24:0:-1],p,2*p[-1:]-p[-2:-26:-1]] if len(p)>30 else p
    v=np.linalg.norm(np.gradient(gf(e,7,axis=0),axis=0),axis=1)[24:-24]*120
    return v,{b:yaw(G[:,I[b]],b) for b in('Hips','UpperChest','Head')},H[:,I['Hips'],2]
def measure(f,src,f0):
    d=np.load(f);G,H=d['G'],d['H'];n=len(G);s=np.load(W_+'cmp/'+src+'.npz');Gs,Hs=s['G'],s['H'];L=len(Gs)-1;s=dict(s);s.setdefault('TV',np.array([0,-float(s['travel']),0]));k=(f0+np.arange(-30,n+30));o=np.floor(k/L)[:,None,None]*s['TV'];q=k%L
    vs,ys,zs=sig(Gs[q],Hs[q]+o);vs=vs[30:-30];ys={b:y[30:-30] for b,y in ys.items()}
    # the clip continues the loop: put the loop's 30 frames before it, so the speed at the join is right
    Hp=Hs[q[:30]]+o[:30];Hp=Hp-(Hs[f0%L]+np.floor(f0/L)*s['TV'])[0]*0;jn=Hs[f0%L,I['Hips']]+np.floor(f0/L)*s['TV'];H2=np.r_[Hp-jn+H[0,I['Hips']],H];v,y,z=sig(np.r_[Gs[q[:30]],G],H2);v=v[30:];y={b:a[30:] for b,a in y.items()}
    idle=src=='Idle';turn=abs(float(d['yaw'][-1]-d['yaw'][0])) if 'yaw' in d.files else 0
    dv=np.abs(gf(v-vs,4));dy=np.max([np.abs((y[b]-y[b][0])-(ys[b]-ys[b][0])) for b in y],0)
    hit=(dv>(.12 if idle else .2))|(dy>(6 if idle else 10));r=int(np.argmax(hit)) if hit.any() else n
    m=gf(v,18) # without the bob of each step
    v1=m[-1];
    if turn>20: e=int(np.argmax(np.abs(y['Hips']-y['Hips'][0])>turn/2));w='media vuelta del giro'
    elif 'Stop' in f: e=int(np.argmax(m<.35));w='casi quieta (<0,35 m/s)'
    elif idle: e=int(np.argmax(m>.75));w='caminando (>0,75 m/s)'
    elif 'To_Run' in f: e=int(np.argmax(m>2.));w='corriendo (>2 m/s)'
    else: e=int(np.argmax(m<1.6));w='paso de caminata (<1,6 m/s)'
    return dict(duracion=round((n-1)/120,2),visible=round(r/120,2),efecto=round(e/120,2),que=w)
if __name__=='__main__':
    out={};D=_v[1].split(',')
    for a in _v[2:]:
        c,r=a.split('=');src,x=r.split('@');fr,wt=(x.split('/')+['0'])[:2];f=[f'{d}/{c}.npz' for d in D if os.path.exists(f'{d}/{c}.npz')][0];m=measure(f,src,int(fr));m.update(desde=src,cuadro=int(fr),espera_max=round(int(wt)/120,2),total_visible=round(int(wt)/120+m['visible'],2),total_efecto=round(int(wt)/120+m['efecto'],2));out[c]=m
        print(f"{c:28s} {src:5s}@{fr:>3s} dura {m['duracion']:.2f} espera {m['espera_max']:.2f} visible +{m['visible']:.2f} efecto +{m['efecto']:.2f} {m['que']}")
    json.dump(out,open(_v[0],'w'),indent=1,ensure_ascii=False)
