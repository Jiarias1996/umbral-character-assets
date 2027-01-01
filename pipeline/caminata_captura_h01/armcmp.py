"""armed clips against the armed person: swing of the weapon and share of the bounce kept by each hand. armcmp.py out.json"""
import sys;_o=sys.argv[1];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from arma import *;from src import Src
def met(hp,ua,Lh,Rh,fps):
    d=lambda x:x-gf(x,fps*.55,axis=0,mode='nearest');y=lambda v:np.degrees(np.unwrap(np.arctan2(v[:,1],v[:,0])));w=Lh-Rh;s=slice(int(fps*.3),-int(fps*.3));g,h,p=(d(y(q))[s] for q in(w,ua,hp[1]));z=d(hp[0][:,2])[s];k=lambda q:float((d(q[:,2])[s]*z).sum()/(z*z).sum());pit=np.degrees(np.arcsin(w[:,2]/np.linalg.norm(w,axis=1)));return dict(arma_con_hombros_corr=round(float(np.corrcoef(g,h)[0,1]),2),hombros_con_pelvis_corr=round(float(np.corrcoef(h,p)[0,1]),2),vaiven_arma_grados=round(float(g.std()*2.83),1),cabeceo_arma_grados=round(float(d(pit)[s].std()*2.83),1),rebote_mano_delantera=round(k(Lh),2),rebote_mano_trasera=round(k(Rh),2))
out={}
for n,(a,b) in dict(FW=(655,810)).items():
    J=Src(f'/home/claude/mocap/100style/Swat_{n}.bvh',heading=np.array([0,-1,0.])).J;q={k:v[a:b] for k,v in J.items()};out['persona armada (100STYLE Swat_FW)']=met(((q['Lth']+q['Rth'])/2,q['Lth']-q['Rth']),q['Lua']-q['Rua'],q['Lhand'],q['Rhand'],60)
for c in('Shotgun_Low_Walk','Shotgun_Aim_Walk','Pistol_Aim_Walk','Shotgun_Low_Stealth','Shotgun_Low_Run'):
    d=np.load(W_+f'arm/{c}.npz');L=len(d['G'])-1;TV=np.array(d['TV']) if 'TV' in d.files else np.array([0,-float(d['travel']),0]);H=np.concatenate([d['H'][:-1]+k*TV for k in range(3)]);g=lambda k:H[:,I[k]];out[c]=met(((g('LeftUpperLeg')+g('RightUpperLeg'))/2,g('LeftUpperLeg')-g('RightUpperLeg')),g('LeftUpperArm')-g('RightUpperArm'),g('LeftHand'),g('RightHand'),120)
for k,v in out.items(): print(k,v)
json.dump(out,open(_o,'w'),indent=1,ensure_ascii=False)
