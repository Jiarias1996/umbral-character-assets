"""moments with both forearms up covering the face, reached fast: p2_cubre.py take..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from contacts import smooth
def go(i):
    S=Src(f'/home/claude/mocap/cmu/{i}.bvh',heading=np.array([0,-1,0.]));smooth(S,10);J=S.J;h=J['head'];o=[]
    l=J['Lth']-J['Rth'];l=unit(l*[1,1,0]);fw=np.stack([l[:,1],-l[:,0],0*l[:,0]],1)
    hz=np.minimum(J['Lhand'][:,2],J['Rhand'][:,2])-h[:,2];d=np.maximum(np.linalg.norm(J['Lhand']-h,axis=1),np.linalg.norm(J['Rhand']-h,axis=1));f=np.minimum(((J['Lhand']-h)*fw).sum(1),((J['Rhand']-h)*fw).sum(1));lean=(h[:,2]-J['hips'][:,2])
    sc=hz-.5*np.maximum(d-.25,0)+np.minimum(f,0.1)
    for a in np.argsort(-sc)[:4000:5]:
        if a<40 or a>S.n-50: continue
        if all(abs(a-x[1])>60 for x in o): o.append((sc[a],int(a),hz[a],d[a],f[a],hz[a]-hz[a-30:a].min(),hz[a]-hz[a:a+45].min()))
        if len(o)>3: break
    return [f"{i} {x[1]} mano-cabeza z {x[2]:.2f} dist {x[3]:.2f} adelante {x[4]:.2f} sube30 {x[5]:.2f} baja45 {x[6]:.2f} sc {x[0]:.2f}" for x in o]
for i in sys.argv[1:]: print('\n'.join(go(i)))
