"""how much wider each human must step so that shins and boots do not cross, measured on the meshes -> H/anchos.json    h_ancho.py NN"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from h_med import *
n=sys.argv[1];T=target(n);T.wx=0.;S=base();shinfield(T);shinfield(S);st=dict(h_estilos.E[n]);st.pop('_',None)
def part(B,G,H):
    o={}
    for k,q in(('L','R'),('R','L')):
        F=FULL[q];kn=B.RH[B.I[FULL[k]+'LowerLeg']][2]
        for nm,ix in(('pie',B.lp[k][B.P[B.lp[k]][:,2]<.13]),('cana',B.lp[k][(B.P[B.lp[k]][:,2]>=.13)&(B.P[B.lp[k]][:,2]<kn)]),('muslo',B.lp[k][B.P[B.lp[k]][:,2]>=kn])):
            p=skin(B,G,H,ix);i=B.I[F+('UpperLeg' if nm=='muslo' else 'LowerLeg')];fl,a,b=(B.thigh[q],-.06,B.LT[q]) if nm=='muslo' else (B.shin[q],.02,B.LS[q]-.02);l=np.einsum('ncb,nmc->nmb',G[:,i],p-H[:,i][:,None]);r=np.hypot(l[...,0],l[...,2]);ins=(l[...,1]>(.1 if nm=='muslo' else a))&(l[...,1]<b);g=np.where(ins,r-bil(fl,np.arctan2(l[...,0],l[...,2])/(2*np.pi)*NT,(l[...,1]-a)/(b-a)*(NZ-1)),1.);o[nm]=min(o.get(nm,1),float(np.percentile(g.min(1),1)))
    return o
CL=('Walk','Run','Stealth','Walk_Turn_Left_90','Strafe_Left','Limp_Run');D={c:np.load(f'/home/claude/work/M/cmp/{c}.npz') for c in CL};src={c:part(S,D[c]['G'][::3].astype(float),D[c]['H'][::3]) for c in CL};out={}
for w in(0,.008,.016,.024,.032,.04,.048):
    s2=dict(st);s2['width']=st.get('width',0)+w;r={}
    for c in CL: d={k:D[c][k] for k in D[c].files};G,H,_=retarget(d,T,s2,arms=False);r[c]=part(T,G[::3],H[::3])
    bad={c:{k:round(v*1000) for k,v in r[c].items() if k!='muslo' and v<min(-.006,src[c][k]-.004)} for c in CL};bad={c:b for c,b in bad.items() if b};out[w]=(r,bad)
    if w==0: print(n,'al principio',bad,'muslo',{c:round(r[c]['muslo']*1000) for c in CL})
    if not bad: break
print(n,'ancho +',w,'queda',bad,'muslo',{c:round(r[c]['muslo']*1000) for c in CL},'ella',{c:{k:round(v*1000) for k,v in src[c].items()} for c in('Walk','Run')} if n=='06' else '')
import json;json.dump(w,open(f'{HW}{n}/ancho.json','w'))
