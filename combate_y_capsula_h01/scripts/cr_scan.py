"""head yaw (yellow) / pitch (cyan) against the trunk, trunk yaw (grey), wrist-to-head distance L orange R blue, pelvis speed (green): cr_scan.py out take[:a:b]..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_over import *
from scipy.ndimage import gaussian_filter1d as gf
T=sys.argv[2:];W,H=1800,150;im=Image.new('RGB',(W,H*len(T)),(20,24,28));D=ImageDraw.Draw(im)
for k,t in enumerate(T):
    i,*q=t.split(':');S=Src(path(i),heading=np.array([0,-1,0.]));a,b=(int(q[0]),int(q[1])) if q else(0,S.n-1);J=S.J;y=H*k+H//2
    f=lambda R:np.einsum('nij,j->ni',R,np.array([0,-1.,0]));hd_,tr_=f(S.R['head']),f(S.R['sp3']);ya=lambda v:np.degrees(np.unwrap(np.arctan2(v[:,0],-v[:,1])));pi=lambda v:np.degrees(np.arcsin(v[:,2]))
    c=[((ya(hd_)-ya(tr_)+180)%360-180,(255,220,90)),(pi(hd_)-np.median(pi(hd_)),(90,220,230)),(((ya(tr_)-ya(tr_)[a]+180)%360-180)/2,(130,130,130)),(70-np.linalg.norm(J['Lhand']-J['head'],axis=1)*100-0,(240,150,60)),(70-np.linalg.norm(J['Rhand']-J['head'],axis=1)*100,(90,140,250)),(np.linalg.norm(np.gradient(gf(J['hips'][:,:2],8,axis=0),axis=0),axis=1)*120*50-70,(90,190,90))]
    X=lambda g:(g-a)/(b-a)*W
    for g in range(a-a%100+100,b,100): D.line([X(g),H*k,X(g),H*k+H],fill=(45,50,58));D.text((X(g)+2,H*k+H-12),str(g),fill=(150,150,150)) if (b-a)<5000 or g%200==0 else 0
    D.line([0,y,W,y],fill=(70,70,80))
    for v,col in c: D.line([(X(g),y-np.clip(v[g],-74,74)*1.) for g in range(a,b,3)],fill=col)
    D.text((3,H*k+2),t,fill='white')
im.save(sys.argv[1])
