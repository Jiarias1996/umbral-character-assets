"""angles that do not depend on the heading: adapted turning takes against the capture, and timing of the delivered clips"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
from src import *
A_=sys.argv[2] if len(sys.argv)>2 else '90';yaw=lambda v:np.degrees(np.unwrap(np.arctan2(v[:,0],-v[:,1])));pf=lambda l:np.c_[l[:,1],-l[:,0],l[:,0]*0];pit=lambda v:np.degrees(np.arcsin(v[:,2]/np.linalg.norm(v,axis=1)));S={}
for k,(a,b) in (dict(t17=(52,250),t19=(48,262),w19=(82,300),w17=(121,325)) if A_=='90' else dict(u1l=(56,250),u1r=(54,250),v4l=(120,345),v4r=(140,395))).items():
    d=np.load(f'/home/claude/work/{k}.npz');N=[str(x) for x in d['names']];H=lambda n:d['H'][a:b,N.index(n)];s=lambda n:d['src_'+n][a:b];o={};m=lambda x,y:round(float(np.abs(x-y).mean()),1)
    o['pelvis rumbo']=m(yaw(pf(s('Lth')-s('Rth'))),yaw(pf(H('LeftUpperLeg')-H('RightUpperLeg'))));o['hombros rumbo']=m(yaw(pf(s('Lua')-s('Rua'))),yaw(pf(H('LeftUpperArm')-H('RightUpperArm'))))
    for e,F,n in(('L','Left','izq'),('R','Right','der')):
        o['rodilla '+n]=m(ang(s(e+'sh')-s(e+'th'),s(e+'ft')-s(e+'sh')),ang(H(F+'LowerLeg')-H(F+'UpperLeg'),H(F+'Foot')-H(F+'LowerLeg')));o['codo '+n]=m(ang(s(e+'fa')-s(e+'ua'),s(e+'hand')-s(e+'fa')),ang(H(F+'LowerArm')-H(F+'UpperArm'),H(F+'Hand')-H(F+'LowerArm')))
        p,q=pit(s(e+'toe')-s(e+'ft')),pit(H(F+'Toes')-H(F+'Foot'));o['pie '+n+' inclinación']=m(p-np.median(p),q-np.median(q));u_=(pit(s(e+'toe')-s(e+'ft'))>-40)&(pit(H(F+'Toes')-H(F+'Foot'))>-40);p,q=yaw(s(e+'toe')-s(e+'ft')),yaw(H(F+'Toes')-H(F+'Foot'));g=(q-p+180)%360-180;o['pie '+n+' rumbo']=round(float(np.abs(g[u_]).mean()),1)   # a foot standing on its toe has no heading
       
    S[k]=o;print(k,o)
for n in[f'{p}_{A_}' for p in('Turn_Left','Turn_Right','Walk_Turn_Left','Walk_Turn_Right')]:
    d=np.load(f'/home/claude/work/cmp/{n}.npz');y=abs(d['yaw']);S[n]={f'{g} grados':round(float(np.argmax(y>=g)/120),2) for g in((5,45,80) if A_=='90' else (5,90,160))};print(n,S[n],'raíz final m',d['TV'].round(2))
json.dump(S,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
