"""second half of hf_build.py: normals, atlas textures and the displacement of every shape -> H/NN/ex/face.npz, atlas_*.png.   hf_shapes.py NN
The shape fields are those of humano 01, read in coordinates where brows, eyes, nose, mouth and chin of this face fall on hers"""
import sys,pickle,json;sys.path.insert(0,'/home/claude/scripts');from ex_ras import *
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
from PIL import Image
import os
n_=sys.argv[1];H_=f'/home/claude/work/H/{n_}/';W_=H_+'ex/';FD_=H_+'fx/';CA=json.load(open(H_+'cara.json'));os.makedirs(W_,exist_ok=True)
b=dict(np.load(W_+'build.npz'));T0=b['T0'];DM=b['DM'];V,F,UV,NR,MT,TG=(b[k].copy() for k in('V','F','UV','NR','MT','TG'));SW=b['SW'];PK=pickle.load(open(FD_+'bakes.pkl','rb'));V=V-T0;ok=b['ok'];F,UV,NR,MT=F[ok],UV[ok],NR[ok],MT[ok]
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12);XM=-1.6;MM=.08;RE=14.;RS=15.1;part=TG[:,0].astype(int);n=len(V)
EY={'L':b['eyeL']-T0,'R':b['eyeR']-T0};CC={'L':b['CL'],'R':b['CR'],'M':b['CM']}
# ---- welded smooth normals: vertices that share a place share a normal, except the two lips and the inner parts
grp=np.where(part<=3,0,part)
def weld_key():
    k=np.round(V*50).astype(np.int64);side=np.where((part==3)&(TG[:,1]<1e-6)|(part==4),TG[:,2],0).astype(np.int64);_,i=np.unique(np.c_[k,grp,side],axis=0,return_inverse=True);return i.ravel()
WK=weld_key()
def vnorm(P):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o=np.zeros((WK.max()+1,3))
    e=P[F];A=[]
    for i in range(3): u=nz(e[:,(i+1)%3]-e[:,i]);w=nz(e[:,(i+2)%3]-e[:,i]);a=np.arccos(np.clip((u*w).sum(1),-1,1));np.add.at(o,WK[F[:,i]],nz(fn)*a[:,None])
    return nz(o)[WK]
GN=vnorm(V)
# corner normals: old skin keeps its own; the patches use geometry inside and the old skin at the rim
sk=part[F].max(1)==0;CN=GN[F].copy();CN[sk]=nz(NR[sk]);vn=np.zeros((n,3));np.add.at(vn,F[sk].ravel(),nz(NR[sk]).reshape(-1,3));has=np.linalg.norm(vn,axis=1)>0;vn=nz(vn)
idx=np.where(has&(part==0))[0];t=cKDTree(V[idx]);mix=(part[F]<=3)&~sk[:,None];vi=F[mix];dd,jj=t.query(V[vi]);k=1-ss(dd/3.5);k=np.where(part[vi]==0,1,k);CN[mix]=nz(GN[vi]*(1-k[:,None])+vn[idx[jj]]*k[:,None])
# ---- atlas
AWD,AH=2048,1024;AC=np.zeros((AH,AWD,3),np.float32);AR=np.zeros_like(AC);AN=np.zeros_like(AC);AC[:]=(.45,.2,.18);AR[:]=(1,.5,0);AN[:]=(.5,.5,1)
pm=MT==1;cor=(part[F]<=3).all(1)&pm
px=UV[cor]*[AWD,-AH]+[0,AH];im_,_,ti=raster(px,np.zeros(px.shape[:2]),np.concatenate([CN[cor],V[F[cor]]],2),AWD,AH)
def dil(img,m,it=12):
    img=img.copy();m=m.copy()
    for _ in range(it):
        s=np.zeros_like(img);c=np.zeros(m.shape)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(m,(dy,dx),(0,1));s+=np.roll(img,(dy,dx),(0,1))*r[...,None];c+=r
        new=(~m)&(c>0);img[new]=s[new]/c[new][:,None];m|=new
    return img
for k,p in PK.items():
    B=p['B'];h,w=B['y'].shape;ax,ay=p['at'];bx=p['box'];m=B['ti']>=0;sl=(slice(ay,ay+h),slice(ax,ax+w));c=dil(B['c'],m,40);AC[sl]=c;AR[sl]=dil(B['orm'],m,40)
    N=dil(B['N'],m,40);vN=nz(im_[sl][...,:3]);P=im_[sl][...,3:];inside=ti[sl]>=0
    X,Z=np.meshgrid(bx[0]+(np.arange(w)+.5)*MM,bx[3]-(np.arange(h)+.5)*MM)
    if k=='M':   # the seam of the old lips leaves steps: soften them next to the lip line
        q=cKDTree(p['C']).query(np.stack([X,Z],-1).reshape(-1,2))[0].reshape(h,w);wn_=ss((q-1.5)/5.)*.9;c2=gf(c,(5,5,0));a=np.exp(-(q/2.2)**2)[...,None]*.75;AC[sl]=c*(1-a)+c2*a
        rim=np.exp(-(q/.75)**2)[...,None];AC[sl]*=1-.25*rim*np.array([.6,1,1])
    else:
        C=p['C'];q=cKDTree(C).query(np.stack([X,Z],-1).reshape(-1,2))[0].reshape(h,w);wn_=ss((q-4.5)/5.)*(1-.0)
        # what was painted as eye must not stay on the lids: near the edge take the colour from a little further out
        XZ=np.stack([X,Z],-1).reshape(-1,2);Cd=np.concatenate([C+(np.roll(C,-1,0)-C)*f for f in np.linspace(0,1,6,endpoint=False)]);q_,ii=cKDTree(Cd).query(XZ);ins=np.zeros(len(XZ),bool);C1=np.roll(C,-1,0)
        for p0,p1 in zip(C,C1): cr=(p0[1]>XZ[:,1])!=(p1[1]>XZ[:,1]);xx=(p1[0]-p0[0])*(XZ[:,1]-p0[1])/np.where(p1[1]==p0[1],1e-9,p1[1]-p0[1])+p0[0];ins^=cr&(XZ[:,0]<xx)
        u_=nz(XZ-Cd[ii])*np.where(ins,-1,1)[:,None];qs=np.where(ins,-q_,q_);to=np.where(Cd[ii][:,1]>C[:,1].mean(),.55,1.15);z_=np.clip(qs,0,2.6);go=np.maximum(to+z_*(1-to/2.6),qs);S_=Cd[ii]+u_*go[:,None];uv_=np.stack([(S_[:,0]-bx[0])/MM/w,1-(bx[3]-S_[:,1])/MM/h],-1);col=samp(gf(c,(3,3,0))[::-1],uv_).reshape(h,w,3);al=(1-ss((qs-1.8)/1.2)).reshape(h,w,1);c=c*(1-al)+col*al;up_z=(Z>p['C'][:,1].mean()+1)&(np.abs(X-p['C'][:,0].mean())<15);be=(ss((qs-.9)/.8)*(1-ss((qs-4.6)/2.2))).reshape(h,w)*up_z;be=gf(be.astype(np.float32),6)[...,None];AC[sl]=c*(1-be)+gf(c,(7,16,0))*be
        # the painted lashes went away with the old eye: a dark line along the upper lid, thinner on the inner corner, and a hint on the lower one
        c=AC[sl];upn=Cd[ii][:,1]>np.interp(Cd[ii][:,0],[C[:,0].min(),C[:,0].max()],[C[C[:,0].argmin(),1],C[C[:,0].argmax(),1]])+.25;tx=(Cd[ii][:,0]-C[:,0].min())/np.ptp(C[:,0]);tx=tx if k=='L' else 1-tx;PE=CA.get('pestana',.72);wd=.55+.55*ss(tx/.7);ln=np.where(upn,PE*(.45+.55*ss(tx/.45))*(1-ss((qs-wd*.45)/wd)),.30*PE*(1-ss((qs-.25)/.6))).reshape(h,w,1);ln=gf(ln.astype(np.float32),(2,3,0));AC[sl]=c*(1-ln)+np.array([.10,.065,.055])*ln*np.clip(c.mean()/.5,.5,1.2)
    t_=nz(np.array([1.,0,0])-vN*vN[...,:1]);bt=np.cross(vN,t_);bt*=np.sign(bt[...,2:3]);tgt=nz(N*wn_[...,None]+vN*(1-wn_[...,None]));L=np.stack([(tgt*t_).sum(-1),(tgt*bt).sum(-1),(tgt*vN).sum(-1)],-1);L=np.where(inside[...,None],L,[0,0,1.]);L=nz(np.stack([L[...,0],L[...,1],np.maximum(L[...,2],.25)],-1));AN[sl]=dil(L*.5+.5,inside,20)

# eyeballs: what the old texture paints (grey blue, dark rim), on a clean disk
S=512;y_,x_=np.mgrid[0:S,0:S];u=(x_+.5-256);v=(256-y_-.5);r=np.hypot(u,v)/250*100;a=np.arctan2(v,u);rng=np.random.default_rng(5)
def fib(nf,seed): g=np.random.default_rng(seed);return sum(g.uniform(.3,1)*np.cos(k*a+g.uniform(0,6.28)+.6*np.sin(r*.35+g.uniform(0,6))) for k in g.integers(18,70,nf))/nf**.5
IR=float(np.degrees(np.arcsin(np.mean([CA['eye'][e]['iris'][2] for e in'LR'])/14.)));PU=CA.get('pupila',7.2)
def paint():
    I_=[];S_=[]
    for e in'LR':
        p=PK[e];B=p['B'];bx=p['box'];h,w=B['y'].shape;X,Z=np.meshgrid(bx[0]+(np.arange(w)+.5)*MM,bx[3]-(np.arange(h)+.5)*MM);q=CA['eye'][e];C=p['C'];r_=np.hypot(X-(q['iris'][0]-T0[0]),Z-(q['iris'][1]-T0[2]));ins=np.zeros(X.shape,bool)
        for p0,p1 in zip(C,np.roll(C,-1,0)): cr=(p0[1]>Z)!=(p1[1]>Z);ins^=cr&(X<(p1[0]-p0[0])*(Z-p0[1])/np.where(p1[1]==p0[1],1e-9,p1[1]-p0[1])+p0[0])
        ri=q['iris'][2];m=ins&(r_>.48*ri)&(r_<.82*ri)&(Z<q['iris'][1]-T0[2]+.5);I_.append(B['c'][m]);m=ins&(r_>1.15*ri);c=B['c'][m];S_.append(c[c.sum(1)>=np.percentile(c.sum(1),60)])
    I_=np.concatenate(I_);S_=np.concatenate(S_);l=I_.sum(1);return .86*np.median(I_[(l>np.percentile(l,15))&(l<np.percentile(l,75))],0),np.median(S_,0)
IC,SC=paint();IC=np.array(CA.get('iris_color',IC));IC=IC*np.clip(CA.get('iris_luz',1.)*1.,.3,3);print('iris',IC.round(3),'blanco',SC.round(3),'IR',round(IR,1))
t_=np.clip((r-PU)/(IR-PU),0,1);f=fib(16,3)[...,None]*.5;k_i=IC/.155;iris=IC*(1+.20*f)+np.array([.055,.035,.01])*k_i.clip(.4,1.6)*np.exp(-((t_-.22)/.16)**2)[...,None]+np.array([.03,.032,.035])*k_i.clip(.4,1.6)*np.exp(-((t_-.7)/.2)**2)[...,None]
rim=ss((t_-.74)/.26)[...,None];iris=iris*(1-.72*rim);pup=(1-ss((r-PU+.5)/1.1))[...,None];iris=iris*(1-pup)+np.array([.018,.016,.018])*pup
nse=gf(rng.normal(size=(S,S)),9);nse/=nse.std();vein=np.clip(fib(10,9)-1.0,0,None)*ss((r-34)/25);SB=.55*np.array([.585,.55,.55])+.45*np.clip(SC*(.56/max(SC.mean(),.2)),.38,.66);scl=SB*CA.get('blanco',.86)*(1+.018*nse[...,None])-np.array([.0,.05,.045])*np.clip(vein,0,1.2)[...,None]-np.array([.06,.13,.12])*ss((r-38)/24)[...,None]
k=ss((r-IR+1.0)/2.2)[...,None];AC[0:S,1400:1400+S]=iris*(1-k)+scl*k;AR[0:S,1400:1400+S]=np.array([1,.14,0]);AR[0:S,1400:1400+S,1]=52/255.
# teeth and gums; swatches of the inside of the mouth
WT=np.array([8.3,6.6,7.6,6.9,6.8,9.5])
for y0,up in((600,1),(800,0)):
    w=WT*(1 if up else .82);tot=float(b['tot'] if up else b['totl']);H_,W2=180,524;y_,x_=np.mgrid[0:H_,0:W2];s_=np.abs(((x_-4)/520-.5)*2*tot);ed=np.r_[0,np.cumsum(w)];k=np.clip(np.searchsorted(ed,s_.ravel(),side='right')-1,0,5).reshape(s_.shape);f=(s_-ed[k])/w[k];e_=np.minimum(f,1-f);q=(y_-4)/80.
    base=np.array(CA.get('diente',[.66,.615,.54]))*(1-.10*k[...,None]/5);base=base*(1-.10*ss((q-.45)/.5)[...,None]*np.array([.3,.8,1.6]))*(1-np.array([.20,.24,.30])*np.exp(-(e_/.035)**2)[...,None]);base+=.03*gf(rng.normal(size=s_.shape),4)[...,None]*4;base=base*(1-.25*(1-ss(q/.12))[...,None]*np.array([.6,.5,.3]))
    gl=.98-.16*np.exp(-(e_/.14)**2);g=ss((q-gl)/.05)[...,None];gum=np.array([.50,.235,.225])*(1+.05*gf(rng.normal(size=s_.shape),5)[...,None]*8);AC[y0:y0+H_,864:864+W2]=base*(1-g)+gum*g;AR[y0:y0+H_,864:864+W2]=(1,.22,0)
y_,x_=np.mgrid[590:900,1400:1900];t_=np.clip((x_-1420)/90,0,5);co=np.array([[.50,.24,.23],[.44,.19,.18],[.30,.10,.095],[.12,.035,.035],[.035,.012,.012],[.012,.005,.005]]);i=np.minimum(t_.astype(int),4);AC[590:900,1400:1900]=co[i]*(1-(t_-i)[...,None])+co[i+1]*(t_-i)[...,None];AR[590:900,1400:1900]=np.stack([np.ones_like(t_),np.clip(.35+.25*t_,0,.95),0*t_],-1)
y_,x_=np.mgrid[925:1018,1415:1525];AC[925:1018,1415:1525]=np.array([.50,.25,.24])*(1-.6*ss((y_-930)/90.))[...,None]*(1-.18*np.exp(-((x_-1468)/5.)**2))[...,None];AR[925:1018,1415:1525]=(1,.45,0)
for n_,a_ in(('color',AC),('orm',AR),('normal',AN)): Image.fromarray((np.clip(a_,0,1)*255+.5).astype(np.uint8)).save(W_+f'atlas_{n_}.png')

# ================= shapes =================
x,y,z=V.T;C_=CC['M'];XC=(C_[:,0].min()+C_[:,0].max())/2;HM=np.ptp(C_[:,0])/2;ZM=ML_z=float((np.array(CA['mouth'])[:,1]-T0[2]).mean());XR,ZR=x.copy(),z.copy()
ipd=(CA['eye']['L']['iris'][0]-CA['eye']['R']['iris'][0])/2;zsub,zch=CA['sub']-T0[2],CA['chin']-T0[2]
lv=[zch,ZM,zsub,1587.5];sx=np.interp(z,lv,[22.3/HM,22.3/HM,18./CA['ala'],30.5/ipd]);x0_=np.interp(z,lv,[XC,XC,XM,XM]);s=(x-x0_)*sx
def brow(s_):
    o=np.zeros(len(s_))
    for e,q in(('L',1),('R',-1)):
        B_=np.array(CA['brow'][e])-T0[[0,2]];a=(B_[:,0]-XM)*30.5/ipd*q;k=np.argsort(a);m=s_*q>=0;o[m]=np.interp(s_[m]*q,a[k],B_[k,1])
    return o
b1_=np.interp(np.abs(s),[12,33,50],[1604,1609.5,1602]);bt_=brow(s);zk=[zch-60,zch,ZM,zsub,1587.5];ck=[1425.,1485.,1524.5,1543.,1587.5];z=np.where(ZR<=1587.5,np.interp(ZR,zk,ck),np.where(ZR<bt_,1587.5+(ZR-1587.5)*(b1_-1587.5)/(bt_-1587.5),b1_+(ZR-bt_)))
BD=float(np.clip(np.mean([np.array(CA['brow'][e])[:,1].mean()-T0[2]-1587.5 for e in'LR'])/17.7,.55,1.25));print('ceja: factor',round(BD,2),'ancho de boca',round(HM,1))
def poly_d(P):   # signed distance to a polygon in the front view, negative inside
    P=np.array(P)-T0[[0,2]];q=np.stack([XR,ZR],1);ins=np.zeros(len(q),bool);dm=np.full(len(q),1e9)
    for a,c in zip(P,np.roll(P,-1,0)):
        cr=(a[1]>q[:,1])!=(c[1]>q[:,1]);ins^=cr&(q[:,0]<(c[0]-a[0])*(q[:,1]-a[1])/np.where(c[1]==a[1],1e-9,c[1]-a[1])+a[0]);u=c-a;tt=np.clip(((q-a)@u)/(u@u),0,1);dm=np.minimum(dm,np.linalg.norm(q-a-tt[:,None]*u,axis=1))
    return np.where(ins,-dm,dm)
hair=ss((ZR-(CA.get('pelo_z',1690)-T0[2])+6)/6)
if 'pelo' in CA: hair=np.maximum(hair,ss(1-poly_d(CA['pelo'])/5.))
act=(part<=3)&(y<-5);hw=SW[:,list(b['wn']).index('Head')];hw=np.where(part==0,hw,1)
fr=np.where((part<=3)&(y<-20))[0];t=cKDTree(V[fr]);SN=GN.copy();near=t.query_ball_point(V[fr],7.);SN[fr]=nz(np.array([(GN[fr[j]]*1).sum(0) for j in near]))
g=lambda x0,z0,sx,sz:np.exp(-((s-x0)/sx)**2-((z-z0)/sz)**2)
eD=np.where((part==1)|(part==2),TG[:,1],99.);eD[(TG[:,4]>0)&((part==1)|(part==2))]=0;lm=ss((eD-.5)/8.5)          # nothing but the lids moves the lid edge
skin=(part<=3).astype(float)*ss((-20-y)/15)*ss((hw-.5)/.5)*(1-hair)
def tang(dx,dz,dn=0.,m=1.):
    """along the surface, plus dn outwards"""
    D=np.stack([dx*np.ones(n),np.zeros(n),dz*np.ones(n)],1);N=SN;T=D-N*(D*N).sum(1,keepdims=True);l=np.linalg.norm(T,axis=1,keepdims=True);T*=np.clip(np.linalg.norm(D,axis=1,keepdims=True)/np.maximum(l,1e-9),1,1.35);return (T+N*(dn*np.ones(n))[:,None])*(skin*m)[:,None]
SH={}
# --- lids
LID={}
from numpy import interp
for e,pc in(('L',1),('R',2)):
    C,sd=CC[e],b['s'+e];c=EY[e];U=C[sd>=0];L_=C[sd<=0];U=U[np.argsort(U[:,0])];L_=L_[np.argsort(L_[:,0])];i=np.where(part==pc)[0];cx=TG[i,3];zu=interp(cx,U[:,0],U[:,1]);zl=interp(cx,L_[:,0],L_[:,1]);LID[e]=(i,zu-zl,zu,zl,c)
def lids(e,up,lo,fu=9.5,fl=8.0,over=0.):
    """up / lo: edge travel in mm (functions of the local opening); the skin slides on the eyeball"""
    i,op,zu,zl,c=LID[e];sd=TG[i,2];D=TG[i,1];fo=TG[i,4];tr=np.where(sd>0,up(op),np.where(sd<0,lo(op),0.));f=np.where(fo>0,1,np.where(sd>0,1-ss(D/fu),1-ss(D/fl)));dz=tr*f;P=V[i];z2=P[:,2]+dz
    sh=lambda z_:c[1]-np.sqrt(np.maximum(RS*RS-(P[:,0]-c[0])**2-(z_-c[2])**2,(.42*RS)**2))
    y1=P[:,1]+f*(sh(z2)-sh(P[:,2]))+f*np.clip(np.abs(dz)/6,0,1)*(sh(P[:,2])-P[:,1]);co=ss((RS*.97-np.hypot(P[:,0]-c[0],z2-c[2]))/2.6);y1=np.where(fo>0,P[:,1],np.minimum(y1,np.maximum(sh(z2),P[:,1]*0-200)));y1=P[:,1]+(y1-P[:,1])*co;over=over*co;y1=np.where((fo==0)&(np.abs(tr)<1e-9),P[:,1],y1);o=np.zeros((n,3));o[i,2]=dz;o[i,1]=np.where(fo>0,0,y1-P[:,1]-over*f*(sd>0))
    k=fo>0;nn=TG[i,5].astype(int);d0=np.zeros(nn.max()+1);r0=(D<1e-6)&(fo==0);d0[nn[r0]]=o[i[r0],1];o[i[k],1]=d0[nn[k]];return o
for e in'LR':
    mx=LID[e][1].max();pr=lambda op:np.clip(op/mx,0,1)**.55
    SH['Blink_'+e]=lids(e,lambda op:-(op*.87+.10*pr(op)),lambda op:op*.13,over=.12)
    SH['Eye_Wide_'+e]=lids(e,lambda op:2.3*pr(op),lambda op:-.9*pr(op),fu=7.,fl=7.)
    SH['Squint_'+e]=lids(e,lambda op:-2.0*pr(op),lambda op:2.5*pr(op))
a_=[lids(e,lambda op:-4.6*np.clip(op/9.5,0,1)**.55,lambda op:-1.3*np.clip(op/9.5,0,1)**.55) for e in'LR'];SH['Lids_Down']=a_[0]+a_[1]
a_=[lids(e,lambda op:1.9*np.clip(op/9.5,0,1)**.55,lambda op:.7*np.clip(op/9.5,0,1)**.55) for e in'LR'];SH['Lids_Up']=a_[0]+a_[1]
# --- brows and forehead
bu=ss((z-1592)/12)*(1-ss((z-1622)/26))*BD**.5
inn=np.exp(-((np.abs(s)-9)/10.5)**2)
wr=np.cos((z-1617+.012*s**2)*2*np.pi/7.5)*np.exp(-((z-1624)/10)**2)
SH['Brow_InnerUp']=tang(-np.sign(s)*.9*np.exp(-((np.abs(s)-12)/9)**2)*bu,6.0*inn*bu,-.45*wr*np.exp(-(s/22)**2)+.5*g(0,1609,14,6),lm)
for e,q in(('L',1),('R',-1)):
    sd_=ss((s*q+3)/6)
    SH['Brow_Down_'+e]=tang(-q*3.0*g(q*14,1604,12,9)*sd_,BD*(-4.3*g(q*15,1606,15,11)-1.6*g(q*36,1610,13,10))*sd_,(1.1*g(q*7.5,1602,5,7)-1.3*g(q*3.0,1603,2.0,8))*sd_,lm)
    SH['Brow_OuterUp_'+e]=tang(0,4.8*np.exp(-((s*q-40)/15)**2)*bu,-.25*wr*ss((s*q-15)/15),lm)
    SH['Cheek_Raise_'+e]=tang(-q*.6*g(q*36,1560,15,14),3.6*g(q*35,1561,16,13),2.0*g(q*35,1566,13,9)-.9*g(q*24,1548,5,10),np.where(eD<90,ss((eD-1)/8),1))+lids(e,lambda op:0*op,lambda op:1.0*np.clip(op/9.5,0,1)**.55)
    SH['Nose_Sneer_'+e]=tang(q*.5*g(q*14,1548,6,7),3.2*g(q*13,1551,8,10)+2.3*g(q*12,1536,10,8),.7*g(q*14,1552,5,7)-1.1*g(q*22.5,1543,3.2,9)+.55*np.cos((z-1584)*2*np.pi/5.)*g(q*4,1584,7,7),lm)
# --- mouth
C=CC['M'];o_=np.argsort(C[:,0]);HWD=22.3;czv=np.interp(XR,C[o_,0],C[o_,1])
mD=cKDTree(C).query(np.stack([XR,ZR],1))[0];al_=ZR-czv-np.clip(np.abs(s)-HWD,0,None)*.35;mside=np.where((part==3)|(part==4)|((part==0)&(TG[:,2]!=0)),TG[:,2],np.sign(al_))
pc=np.clip(1-(s/HWD)**2,0,1)
h=.5*(1-ss((np.abs(s)-8)/(HWD-8)));Bd=4+10*ss(np.abs(s)/HWD)+.45*np.clip(np.abs(s)-HWD,0,None)
jw=ss(.5-al_/(2*Bd)-np.where(np.abs(al_)<1e-9,mside,mside)*h);jw=np.where(part==3,jw,jw);back=ss((-12-(y-DM[1]))/30);jw=jw*back*np.clip((hw-.35)/.65,0,1)**1.5
if 'bigote' in CA:   # the moustache hangs from the upper lip: no jaw in it, and the cheek next to it takes the stretch
    pd_=poly_d(CA['bigote']);bw=ss(1-np.clip(pd_,0,None)/7.);out_=(pd_>0)&(al_<0);bw=np.where(out_,bw*ss((np.abs(s)-HWD*.9)/5),bw);low=(part==3)&(TG[:,2]<0);bw=np.where(low&(np.abs(s)<HWD*.97),0,bw);bw=np.where((part==3)&(TG[:,2]>0),1,bw);jw=jw*(1-bw);mside=np.where((bw>.5)&(part==0),1.,mside)
ax_=np.array([0,-6.,1556.])+[0,DM[1],DM[2]]
def jrot(P,deg): a=np.radians(deg);q=P-ax_;return np.stack([0*q[:,0],.5*(q[:,1]*(np.cos(a)-1)-q[:,2]*np.sin(a)),q[:,2]*(np.cos(a)-1)+q[:,1]*np.sin(a)],1)
DEG=15.
JR=jrot(V,DEG);print('incisivos bajan mm',jrot(np.array([[0,-76,1524.]])+DM*[0,1,1],DEG).round(1))
cor=np.exp(-((np.abs(s)-HWD)/10)**2-(al_/11)**2)*ss(np.abs(s)/12)
jo=JR*(jw*(part<=3))[:,None]+tang(-np.sign(s)*2.2*cor,0,-.4*cor)
up_=(mside>0);lo_=(mside<0);ne=lambda w:np.exp(-(mD/w)**2)
def lipin(D):
    """the inside of the mouth follows the lips"""
    i=np.where(part==4)[0];r0=np.where((part==3)&(TG[:,1]<1e-6))[0];m=np.zeros((int(TG[r0,5].max())+1,3));m[TG[r0,5].astype(int)]=D[r0];k=TG[i,5].astype(int);fr_=TG[i,4][:,None];D[i]=m[k]*(1-fr_)*(np.abs(TG[i,2])[:,None]*.999+.001);return D
def bagjaw(D):
    i=np.where(part==4)[0];w=np.where(TG[i,2]<0,1.,np.where(TG[i,2]>0,0.,.5))*TG[i,4];D[i]+=JR[i]*w[:,None];D[part==8]=JR[part==8];D[part==9]=JR[part==9]*.88;return D
SH['Jaw_Open']=bagjaw(lipin(jo))
TIE=None
if 'pliegue' in CA:   # what still ties both lips inside the fold stays with the upper lip (its lower corners get copies, see the end), so the face at rest is whole
    tie=(part[F]==0).all(1)&(np.ptp(jw[F],axis=1)>.30)&(np.abs(s[F]).mean(1)<HWD*.9)&(np.abs(al_[F]).min(1)<9);print('lazos entre labios',int(tie.sum()));TIE=tie
SH['Lips_Part']=lipin(tang(0,np.where(up_,1.3,-2.6)*pc**.8*ne(8),np.where(up_,.1,.35)*pc*ne(6)))
for e,q in(('L',1),('R',-1)):
    sd_=ss((s*q+2)/8);la=np.exp(-(np.clip(np.abs(s)-HWD,0,None)/15)**2)*ss(np.abs(s)/HWD)*np.exp(-(al_/15)**2)*sd_;fold=np.exp(-((np.abs(s)-30)/3.5)**2-((z-1527)/13)**2)*sd_
    SH['Mouth_Stretch_'+e]=lipin(tang(q*5.2*la,-1.6*la*ss((np.abs(s)-8)/12),-.9*fold+.5*np.exp(-((np.abs(s)-36)/5)**2-((z-1526)/13)**2)*sd_-.4*pc*ne(8)*sd_))
    co_=np.exp(-((np.abs(s)-HWD)/9.5)**2-((al_+1)/11)**2)*sd_
    SH['Mouth_Frown_'+e]=lipin(tang(0,-4.2*co_,-.5*fold+.5*g(q*24,1512,7,7)))
SH['Upper_Lip_Raise']=lipin(tang(0,np.where(up_,1.,0)*(3.4*np.exp(-((np.abs(s)-9)/8)**2)+1.0*pc)*np.exp(-(mD/15)**2)*ss((HWD-np.abs(s))/8+.3),np.where(up_,.5,0)*pc*ne(7)))
SH['Lower_Lip_Down']=lipin(tang(0,np.where(lo_,-1.,0)*(3.6*np.exp(-((np.abs(s)-11)/8)**2)+1.6*pc)*np.exp(-(mD/12)**2)*ss((HWD-np.abs(s))/8+.3),np.where(lo_,.4,0)*pc*ne(7)))
pv=ss(1-mD/9.5)*pc**.5;SH['Lips_Press']=lipin(tang(0,np.where(up_,-1.,1.)*1.35*ss(mD/3.2)*ss(1-(mD-3)/9)*pc**.5*(mD>1e-6)*(part!=4),-1.3*pv*ss(mD/3.5)+.5*np.exp(-((mD-10)/3)**2)*pc**.5))
SH['Chin_Raise']=lipin(tang(0,2.6*g(0,1501,15,11)+np.where(lo_,1.,.55)*1.1*pc*ne(9),1.2*g(0,1503,13,8)+.9*np.where(lo_,1,0)*pc*ne(6)))
SH['Nostril_Flare']=tang(np.sign(s)*1.3*np.exp(-((np.abs(s)-15)/6)**2-((z-1549)/7)**2),.3*np.exp(-((np.abs(s)-14)/6)**2-((z-1549)/7)**2),.7*np.exp(-((np.abs(s)-16)/5)**2-((z-1549)/6)**2))
for k in SH:
    if k.startswith(('Brow_Down','Squint','Cheek_Raise','Nose_Sneer','Mouth_Stretch')): SH[k]=SH[k]*1.3   # so that no clip needs a weight over 1
for k in SH: SH[k][np.abs(SH[k]).max(1)<.012]=0
if TIE is not None and TIE.any():
    from scipy.spatial import cKDTree
    Ft=F[TIE];jt=jw[Ft];low=jt>(jt.min(1,keepdims=True)+jt.max(1,keepdims=True))/2;lv_=np.unique(Ft[low]);hv=np.setdiff1d(np.unique(Ft[~low]),lv_)
    if not len(hv): hv=np.unique(Ft[~low])
    nh_=hv[cKDTree(V[hv]).query(V[lv_])[1]];mp=np.full(len(V),-1);mp[lv_]=len(V)+np.arange(len(lv_));Ft=np.where(low,mp[Ft],Ft);F=F.copy();F[TIE]=Ft;V,SW,GN,part=np.concatenate([V,V[lv_]]),np.concatenate([SW,SW[lv_]]),np.concatenate([GN,GN[lv_]]),np.concatenate([part,part[lv_]])
    for k in SH: SH[k]=np.concatenate([SH[k],SH[k][nh_]])
    WK=np.concatenate([WK,WK.max()+1+np.arange(len(lv_))]);GN=vnorm(V);b_=dict(np.load(W_+'build.npz'))   # the copies weld to nothing; the build keeps the same vertex list
    tg_=b_['TG'][lv_].copy();tg_[:,0]=0;b_.update(V=np.concatenate([b_['V'],b_['V'][lv_]]),SW=SW,TG=np.concatenate([b_['TG'],tg_]),F=F);np.savez(W_+'build.npz',**b_)
names=list(SH);DP=np.array([SH[k] for k in names]);DN=np.zeros_like(DP)
for i,k in enumerate(names): DN[i]=np.where(np.abs(vnorm(V+DP[i])-GN).max(1,keepdims=True)>2e-3,vnorm(V+DP[i])-GN,0)
q_=~(np.linalg.norm(CN,axis=-1)>.5);f_=nz(np.cross(V[F][:,1]-V[F][:,0],V[F][:,2]-V[F][:,0]));f_=np.where(np.linalg.norm(f_,axis=1,keepdims=True)>.5,f_,[0,-1.,0]);CN[q_]=np.repeat(f_[:,None],3,1)[q_];print('normales nulas arregladas',int(q_.sum()))
bad=np.isnan(DP).any()|np.isnan(DN).any()
V=V+T0;EY={k:v+T0 for k,v in EY.items()};np.savez_compressed(W_+'face.npz',V=V/1000,F=F,UV=UV,CN=CN,MT=MT,SW=SW,wn=b['wn'],part=part,names=names,DP=(DP/1000).astype(np.float32),DN=DN.astype(np.float32),eyeL=EY['L']/1000,eyeR=EY['R']/1000)
json.dump(dict(formas={k:dict(vertices=int((np.abs(DP[i]).max(1)>0).sum()),max_mm=round(float(np.linalg.norm(DP[i],axis=1).max()),2)) for i,k in enumerate(names)}),open(W_+'formas.json','w'),indent=1);print(len(names),'formas',len(V),'vertices',len(F),'triangulos nan',bad);print({k:(int((np.abs(DP[i]).max(1)>0).sum()),round(float(np.linalg.norm(DP[i],axis=1).max()),1)) for i,k in enumerate(names)})
