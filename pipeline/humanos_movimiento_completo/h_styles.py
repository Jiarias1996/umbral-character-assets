"""what changes between a neutral walk and a style, measured on the same actor (100STYLE): posture means and amplitudes, per style -> styles.json"""
import sys,json,csv;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from src import Src,ang,unit
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
B='/home/claude/mocap/100style_all/';cuts={r['STYLE_NAME']:r for r in csv.DictReader(open(B+'Frame_Cuts.csv'))}
def feats(st,k):
    c=cuts[st];a,b=int(c[k+'_START']),int(c[k+'_STOP']);S=Src(f'{B}{st}/{st}_{k}.bvh',a,b,heading=np.array([0,-1,0.]));J,R=S.J,S.R;f=S.fps
    hp=gf(J['hips'][:,:2],.5*f,axis=0);v=np.gradient(hp,axis=0)*f;sp=np.linalg.norm(v,axis=1);lat=gf((J['Lth']-J['Rth'])[:,:2],.5*f,axis=0);face=np.arctan2(lat[:,1],lat[:,0])   # facing: +x is her left
    yaw=np.unwrap(face);ok=(np.abs(gf(np.gradient(yaw)*f,.3*f))<np.radians(12))&(sp>.6*np.median(sp)) if k!='ID' else np.ones(S.n,bool)
    Z=Ro.from_euler('z',-yaw[:,None]).as_matrix();l=lambda p:np.einsum('nij,nj->ni',Z,p);o={}
    E=lambda M:np.degrees(Ro.from_matrix(Z@M).as_euler('ZYX'))   # yaw, roll(y), pitch(x)
    eh,et,en=E(R['hips']),E(R['sp3']),E(R['head']);m=lambda x:float(np.mean(x[ok]));s=lambda x:float(np.std((x-gf(x,1.*f))[ok]))
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1))
    for n,e in(('hips',eh),('tho',et),('head',en)): o[n+'_pitch']=m(e[:,2]);o[n+'_yaw_s'],o[n+'_roll_s'],o[n+'_pitch_s']=s(e[:,0]),s(e[:,1]),s(e[:,2])
    tv=l(J['neck']-J['sp1']);o['spine_lean']=m(np.degrees(np.arctan2(-tv[:,1],tv[:,2])));nv=l(J['head']-J['neck']);o['neck_lean']=m(np.degrees(np.arctan2(-nv[:,1],nv[:,2])))
    hz=J['hips'][:,2];o['hip_h']=m(hz)/leg;o['bob_s']=s(hz)/leg;lh=l(J['hips']-np.c_[hp,hz*0]);o['sway_s']=s(lh[:,0])/leg
    for q,sg in(('L',1),('R',-1)):
        Tt=np.swapaxes(R['sp3'],1,2);u=np.einsum('nij,nj->ni',Tt,unit(J[q+'fa']-J[q+'ua']));o[q+'_flex']=m(np.degrees(np.arctan2(-u[:,1],-u[:,2])));o[q+'_flex_s']=s(np.degrees(np.arctan2(-u[:,1],-u[:,2])));o[q+'_abd']=m(np.degrees(np.arcsin(np.clip(sg*u[:,0],-1,1))))
        el=ang(J[q+'fa']-J[q+'ua'],J[q+'hand']-J[q+'fa']);o[q+'_elbow']=m(el);o[q+'_elbow_s']=s(el);w=np.einsum('nij,nj->ni',Tt,J[q+'ua']-J['neck']);o[q+'_sh_up']=m(w[:,2])*100/leg;o[q+'_sh_fw']=m(-w[:,1])*100/leg
        h=np.einsum('nij,nj->ni',Tt,J[q+'hand']-J[q+'ua']);o[q+'_hand_in']=m(-sg*h[:,0])*100/leg;o[q+'_hand_fw']=m(-h[:,1])*100/leg
        ft=l(J[q+'toe']-J[q+'ft']);low=np.linalg.norm(np.gradient(J[q+'toe'],axis=0),axis=1)*f<.25*max(np.median(sp),.2);k_=ok&low;o[q+'_toeout']=float(np.median(np.degrees(np.arctan2(sg*ft[:,0],-ft[:,1]))[k_]));kn=ang(J[q+'sh']-J[q+'th'],J[q+'ft']-J[q+'sh']);o[q+'_knee_st']=float(np.mean(kn[k_]));o[q+'_knee_sw']=float(np.percentile(kn[ok],97))
        if k!='ID': pf=l(J[q+'ft']-np.c_[hp,hz*0]);o[q+'_lat']=float(np.mean(sg*pf[k_,0]))/leg
        else: pf=l(J[q+'ft']-J['hips']);o[q+'_lat']=m(sg*pf[:,0])/leg
    if k!='ID':
        d=l(J['Lft']-J['Rft'])[:,1];d=d*ok;from_=np.fft.rfft(d-d.mean());fr=np.fft.rfftfreq(len(d),1/f);g=(fr>.4)&(fr<2.2);o['cad']=float(fr[g][np.abs(from_[g]).argmax()]);o['speed']=float(np.median(sp[ok]))/leg;o['stride']=o['speed']/o['cad']
    else: o['yaw_slow']=float(np.std(en[:,0]))
    for q in list(o):
        if q.startswith('L_'): o[q[2:]]=(o[q]+o['R_'+q[2:]])/2
    return o
ST=sys.argv[1].split(',');O={}
for st in ST:
    for k in('FW','FR','ID'):
        try: O[f'{st}_{k}']=feats(st,k)
        except Exception as e: print(st,k,repr(e))
json.dump(O,open(f'/home/claude/work/H/styles_{ST[0]}.json','w'),indent=1)
