"""builds the facial geometry of humano 01 in numpy and writes EX/face.npz (used by ex_face.py and ex_export.py).
The skin piece of the body mesh (2985 vertices) becomes a mesh of its own:
 - the skin stays where it was, only split into smaller flat triangles (same surface, same UV, same normals)
 - three patches are rebuilt with clean topology: both eyes (the lids now open where the texture paints them) and the lips (now they can part)
 - new: two eyeballs that turn, teeth, tongue and the inside of the mouth
 - shapes (morph targets) as displacement fields in millimetres
units inside: millimetres; x = her left, y = back, z = up.   ex_build.py  (reads EX/skin.npz, EX/im?.npy, EX/w.npz)"""
import sys,json;sys.path.insert(0,'/home/claude/scripts');from ex_ras import *
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
from PIL import Image
W_='/home/claude/work/EX/';d=np.load(W_+'skin.npz');w0=np.load(W_+'w.npz');im=[np.load(W_+f'im{i}.npy')[...,:3] for i in range(3)]
Vo=d['V']*1000.;use=np.unique(d['F']);re=np.full(len(Vo),-1);re[use]=np.arange(len(use));V=Vo[use];SW=w0['W'][use];F=re[d['F']];UV=d['FU'].astype(float);NR=d['FN'].astype(float)
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
XM=-1.6      # middle of the face
# ---------- 1. finer skin: split long edges of the front of the face (flat split: the surface does not change)
def split(V,SW,F,UV,NR,thr,region):
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,inv=np.unique(e,axis=0,return_inverse=True);inv=inv.ravel();L=np.linalg.norm(V[u[:,0]]-V[u[:,1]],axis=1);mid=(V[u[:,0]]+V[u[:,1]])/2;s=(L>thr)&region(mid)
    nid=np.full(len(u),-1);nid[s]=len(V)+np.arange(s.sum());V=np.concatenate([V,mid[s]]);SW=np.concatenate([SW,(SW[u[s,0]]+SW[u[s,1]])/2]);n=len(F);E=nid[np.stack([inv[:n],inv[n:2*n],inv[2*n:]],1)]
    oF,oU,oN=[],[],[]
    for i in range(n):
        m=E[i]>=0
        if not m.any(): oF.append(F[i]);oU.append(UV[i]);oN.append(NR[i]);continue
        P=list(F[i])+list(E[i]);U=list(UV[i])+[(UV[i,a]+UV[i,b])/2 for a,b in((0,1),(1,2),(2,0))];N=list(NR[i])+[nz(NR[i,a]+NR[i,b]) for a,b in((0,1),(1,2),(2,0))]
        poly=[0]+([3] if m[0] else [])+[1]+([4] if m[1] else [])+[2]+([5] if m[2] else [])
        if m.all(): T=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)]
        elif m.sum()==1: k=int(np.argmax(m));a,b,c=k,(k+1)%3,(k+2)%3;T=[(a,3+k,c),(3+k,b,c)]
        else:
            k=int(np.argmin(m));a,b,c=k,(k+1)%3,(k+2)%3;p,q=3+b,3+c;T=[(p,c,q)]   # edges bc and ca split
            T+=[(a,b,p),(a,p,q)] if np.linalg.norm(V[P[a]]-V[P[p]])<np.linalg.norm(V[P[b]]-V[P[q]]) else [(a,b,q),(b,p,q)]
        for t in T: oF.append([P[j] for j in t]);oU.append([U[j] for j in t]);oN.append([N[j] for j in t])
    return V,SW,np.array(oF),np.array(oU),np.array(oN)
front=lambda p:(p[:,1]<-30)&(np.abs(p[:,0]-XM)<64)&(p[:,2]>1484)&(p[:,2]<1652)
for thr in(7.,5.,4.2): V,SW,F,UV,NR=split(V,SW,F,UV,NR,thr,front)
T=V[F];print('piel fina',len(V),len(F))
# ---------- 2. front bakes
def tang(P,U,N):
    e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0];a,b=U[:,1]-U[:,0],U[:,2]-U[:,0];r=a[:,0]*b[:,1]-b[:,0]*a[:,1];r=np.where(np.abs(r)<1e-14,1e-14,r);t=(e1*b[:,1:]-e2*a[:,1:])/r[:,None];bt=(e2*a[:,:1]-e1*b[:,:1])/r[:,None];return nz(t),np.sign((np.cross(N.mean(1),t)*bt).sum(1))
O=Vo[d['F']];tg,sg=tang(O,d['FU'].astype(float),d['FN'].astype(float))
def bake(x0,x1,z0,z1,mm):
    k=(O[...,0].max(1)>x0)&(O[...,0].min(1)<x1)&(O[...,2].max(1)>z0)&(O[...,2].min(1)<z1)&(O[...,1].min(1)<0);t=O[k];w,h=round((x1-x0)/mm),round((z1-z0)/mm);P=np.stack([(t[...,0]-x0)/mm,(z1-t[...,2])/mm],-1)
    A=np.concatenate([d['FU'][k],d['FN'][k],np.repeat(tg[k][:,None],3,1),np.repeat(sg[k][:,None,None],3,1)],2);a,dz,ti=raster(P,t[...,1],A,w,h);c=samp(im[0],a[...,:2]);r=samp(im[1],a[...,:2]);n=samp(im[2],a[...,:2])*2-1
    N=nz(a[...,2:5]);t_=nz(a[...,5:8]-N*(a[...,5:8]*N).sum(-1,keepdims=True));b=np.cross(N,t_)*np.sign(a[...,8:9]);return dict(c=c,orm=r,N=nz(t_*n[...,:1]+b*n[...,1:2]+N*n[...,2:3]),y=dz,ti=ti)
MM=.08
def look(B,key,x0,z1,x,z): a=B[key];a=a if a.ndim==3 else a[...,None];h,w=a.shape[:2];return samp(a[::-1],np.stack([(x-x0)/MM/w,1-(z1-z)/MM/h],-1))
# ---------- 3. patches
EYE={'L':dict(c=(27.4,-47.3,1587.5),box=(5,59,1565,1611),el=(30.8,1588,18.6,14.4),
  up=[(16.2,1585.9),(17.6,1588.3),(19.6,1590.1),(22,1591.3),(25,1592.0),(28,1592.1),(31,1591.8),(34,1590.8),(37,1589.1),(39.2,1587.3),(40.2,1586.4)],lo=[(16.2,1585.9),(19,1584.5),(22,1583.5),(25,1582.7),(28,1582.3),(31,1582.6),(34,1583.3),(37,1584.6),(39,1585.7),(40.2,1586.4)]),
 'R':dict(c=(-31.5,-47.3,1587.5),box=(-63,-9,1565,1611),el=(-34.2,1588,18.6,14.4),
  up=[(-20.8,1585.9),(-21.8,1588.3),(-23.8,1590.1),(-26.5,1591.5),(-29.5,1591.9),(-32.5,1591.9),(-35.5,1591.6),(-38.3,1590.7),(-41,1589.0),(-42.8,1587.3),(-43.6,1586.3)],lo=[(-20.8,1585.9),(-24,1584.3),(-27,1583.1),(-30,1582.4),(-33,1582.2),(-36.5,1582.6),(-39.5,1583.6),(-42,1585.1),(-43.6,1586.3)])}
RE=14.;RS=RE+1.1
MO=dict(box=(-36.4,31.6,1505.6,1541.),el=(XM,1523.6,28.,16.6),line=[(-23.6,1522.7),(-22,1522.8),(-18,1523.3),(-14,1524.2),(-10,1524.95),(-6,1525.1),(-2,1524.95),(2,1524.9),(6,1525.0),(10,1524.7),(13,1524.1),(16,1523.5),(19,1523.1),(21.0,1523.0)])
from scipy.interpolate import PchipInterpolator as PI
def shell(c,x,z,R=RS): r2=(x-c[0])**2+(z-c[2])**2;return c[1]-np.sqrt(np.maximum(R*R-r2,(.42*R)**2))
def fill(y,bad,it=900):
    from scipy.ndimage import zoom;y=y.copy();y[bad]=np.nan;k=8;g=y[::k,::k];b=np.isnan(g);ii=np.argwhere(~b);g[b]=g[tuple(ii[cKDTree(ii).query(np.argwhere(b))[1]].T)]
    for _ in range(it): p=np.pad(g,1,'edge');a=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4;g=np.where(b,a,g)
    f=zoom(g,k,order=1)[:y.shape[0],:y.shape[1]];f=np.pad(f,((0,y.shape[0]-f.shape[0]),(0,y.shape[1]-f.shape[1])),'edge');o=np.where(np.isnan(y),f,y);return o
VX=[V];WX=[SW];FX=[F];UX=[UV];NX=[NR];MX=[np.zeros(len(F),int)];TAG=[np.zeros((len(V),6))]   # tag: part, ring distance to the edge mm, lid side (+1 up,-1 low), u along (x), lid follow, spare
# part codes: 0 skin 1 eye patch L 2 eye patch R 3 mouth patch 4 lips inside 5 bag up 6 bag low 7 teeth up 8 teeth low 9 tongue 10 ball L 11 ball R
nv=lambda:sum(len(v) for v in VX)
AT=np.zeros((1024,2048,3),np.float32);AR=np.zeros_like(AT);AN=np.zeros_like(AT);AN[:]=(.5,.5,1);AR[:]=(1,.55,0);AH,AWD=1024,2048
def place(a,img,x,y): a[y:y+img.shape[0],x:x+img.shape[1]]=img
def atlas(px,py): return np.stack([px/AWD,1-py/AH],-1)
keep=np.ones(len(F),bool)
def cut(el,extra=None):
    """takes out the triangles inside the ellipse and returns the boundary, grown until every boundary vertex is seen in order from the centre"""
    x,z,a,b=el;q=((V[:,0]-x)/a)**2+((V[:,2]-z)/b)**2<1;q&=V[:,1]<-15;k=q[F].all(1)&keep
    if extra is not None: k|=extra&keep
    near=(((V[:,0]-x)/a)**2+((V[:,2]-z)/b)**2<1.9)&(V[:,1]<-35);near_=near[F].all(1)
    for it in range(60):
        kk=keep&~k;r=F[k];e=np.concatenate([r[:,[0,1]],r[:,[1,2]],r[:,[2,0]]]);r2=F[kk];S=set(map(tuple,np.concatenate([r2[:,[0,1]],r2[:,[1,2]],r2[:,[2,0]]])));L=[tuple(t) for t in e if (t[1],t[0]) in S]
        # a kept triangle that hangs by two or three sides, or edges that were open before, belong to the hole
        nx={};[nx.setdefault(a_,[]).append(b_) for a_,b_ in L];best=[];closed=False
        while nx:
            s=next(iter(nx));o=[s];c=s;cl=False
            while c in nx:
                t=nx[c].pop();nx.pop(c) if not nx[c] else 0
                if t==s: cl=True;break
                o.append(t);c=t
            if (cl,len(o))>(closed,len(best)): best=o;closed=cl
        o=np.array(best);P=V[o][:,[0,2]]-[x,z];an=np.arctan2(P[:,1]/b,P[:,0]/a);dd=np.angle(np.exp(1j*(np.roll(an,-1)-an)));sgn=np.sign(dd.sum());bad=set(o[dd*sgn<=.004].tolist())|set(np.roll(o,-1)[dd*sgn<=.004].tolist())
        rest=set(o.tolist());other=[t for t in L if t[0] not in rest];bad|={v for t in other for v in t}
        if closed and not bad: break
        if not closed: cnt={};[cnt.__setitem__(v,cnt.get(v,0)+1) for t in L for v in t];bad|={v for v,c in cnt.items() if c!=2}
        add_=kk&near_&np.isin(F,list(bad)).any(1)
        if not add_.any(): print('  borde sin resolver',len(bad),closed);break
        k|=add_
    keep[k]=False;print('  quitados',k.sum(),'borde',len(best),'cerrado',closed,'vueltas',it);return np.array(best),k
def zipper(ring,rp,loop,lp,cen):
    """triangles between a closed ring and a closed boundary loop, both star-shaped round cen, counter-clockwise seen from the front"""
    an=lambda p:np.unwrap(np.arctan2(p[:,1]-cen[1],p[:,0]-cen[0]));a,b=an(rp),an(lp)
    if a[-1]<a[0]: raise SystemExit('ring cw')
    if b[-1]<b[0]: loop=loop[::-1];b=an(lp[::-1])
    loop=np.array(loop);lq=V[loop][:,[0,2]];n_,m_=len(ring),len(loop);order=np.argsort(np.linalg.norm(lq-rp[0],axis=1))[:6];bestc=None
    area=lambda p,q,r:(q[...,0]-p[...,0])*(r[...,1]-p[...,1])-(q[...,1]-p[...,1])*(r[...,0]-p[...,0])
    for k in order:   # shortest set of triangles between both rings with none turned over (dynamic programming)
        L_=np.roll(loop,-k);q=np.roll(lq,-k,axis=0);A=np.append(rp,rp[:1],0);B=np.append(q,q[:1],0);dist=np.linalg.norm(A[:,None]-B[None],axis=2)
        ca=np.full((n_+1,m_+1),1e9);cb=ca.copy();ca[:-1]=dist[1:]+1e3*(area(A[:-1,None],B[None],A[1:,None])<2e-3)-0*dist[1:];cb[:,:-1]=dist[:,1:]+1e3*(area(A[:,None],B[None,:-1],B[None,1:])<2e-3)
        D=np.full((n_+1,m_+1),1e12);D[0,0]=0;W=np.zeros((n_+1,m_+1),int)
        for i in range(n_+1):
            for j in range(m_+1):
                if i and D[i-1,j]+ca[i-1,j]<D[i,j]: D[i,j]=D[i-1,j]+ca[i-1,j];W[i,j]=1
                if j and D[i,j-1]+cb[i,j-1]<D[i,j]: D[i,j]=D[i,j-1]+cb[i,j-1];W[i,j]=2
        if bestc is None or D[n_,m_]<bestc[0]: bestc=(D[n_,m_],W,L_)
    c_,W,L_=bestc;i,j=n_,m_;T=[];R_=np.append(ring,ring[0]);L2=np.append(L_,L_[0])
    while i or j:
        if W[i,j]==1: T.append((R_[i-1],L2[j],R_[i]));i-=1
        else: T.append((R_[i],L2[j-1],L2[j]));j-=1
    print('  costura',round(float(c_),1));return np.array(T)
def patch(nm,cont,side,box,el,yfun,off,part,back,rings,extra=None,slit=False):
    """cont [n,2] closed contour ccw from the front; rings fractions 0..1; yfun(x,z,dist)->y"""
    x0,x1,z0,z1=box;B=bake(x0,x1,z0,z1,MM);cz=V[F].mean(1);inb=(((cz[:,0]-el[0])/el[2])**2+((cz[:,2]-el[1])/el[3])**2<1.5)&(cz[:,1]<-15)&(cz[:,0]>x0+.5)&(cz[:,0]<x1-.5)&(cz[:,2]>z0+.5)&(cz[:,2]<z1-.5);hid=inb&(cz[:,1]>look(B,'y',x0,z1,cz[:,0],cz[:,2])[...,0]+.9);fnn=np.cross(V[F][:,1]-V[F][:,0],V[F][:,2]-V[F][:,0]);hid|=inb&(fnn[:,1]>0);extra=hid if extra is None else extra|hid;loop,gone=cut(el,extra);n=len(cont);cen=np.array([el[0],el[1]]);ex=[]
    lx=V[loop][:,[0,2]];la=np.arctan2(lx[:,1]-cen[1],lx[:,0]-cen[0]);lr=np.linalg.norm(lx-cen,axis=1);o_=np.argsort(la);la=la[o_];lr=lr[o_]
    P=[];D=[]
    # each contour point goes out along a direction between its own normal and the centre ray
    ca=np.arctan2((cont[:,1]-cen[1])/el[3],(cont[:,0]-cen[0])/el[2]);q=np.unwrap(ca) if not slit else np.r_[np.arccos(np.clip(1-2*(cont[:n//2+1,0].max()-cont[:n//2+1,0])/np.ptp(cont[:,0]),-1,1)),2*np.pi-np.arccos(np.clip(1-2*(cont[:,0].max()-cont[n//2+1:,0])/np.ptp(cont[:,0]),-1,1))];tgt=np.linspace(0,2*np.pi,n,endpoint=False)+q[0];q=.45*q+.55*(tgt+(q-tgt).mean());dr=np.stack([np.cos(q)*el[2],np.sin(q)*el[3]],1);ang=np.arctan2(dr[:,1],dr[:,0]);R=np.interp(ang,np.r_[la-2*np.pi,la,la+2*np.pi],np.r_[lr,lr,lr])
    from scipy.ndimage import uniform_filter1d as uf
    from scipy.ndimage import minimum_filter1d as mf;R=np.minimum(R-1.3,uf(R,5,mode='wrap')-1.3) if not slit else uf(mf(R,5,mode='wrap'),5,mode='wrap')-1.6;out=cen+nz(dr)*R[:,None]
    for f in rings: p=cont*(1-f)+out*f;P.append(p);D.append(np.linalg.norm(p-cont,axis=1))
    P=np.array(P);D=np.array(D);y=yfun(B,P[...,0],P[...,1],D,np.array(rings)[:,None]);X=np.stack([P[...,0],y,P[...,1]],-1);b0=nv();m=len(rings);idx=b0+np.arange(m*n).reshape(m,n);T=[]
    for i in range(m-1):
        for j in range(n): k=(j+1)%n;a,b,c,e=idx[i,j],idx[i,k],idx[i+1,k],idx[i+1,j];T+=[(a,c,b),(a,e,c)] if (j+(j>n//2))%2 else [(a,e,b),(b,e,c)]
    T=np.array(T);Z=zipper(idx[-1],P[-1],loop,V[loop][:,[0,2]],cen);return dict(B=B,X=X,idx=idx,T=T,Z=Z,D=D,loop=loop,P=P,gone=gone)
def add(X,T,uv,part,tag,mat=1,nr=None,w=None):
    """T indexes global vertices; uv per corner"""
    VX.append(X);h=np.zeros((len(X),SW.shape[1]));h[:,w0_head]=1;WX.append(h if w is None else w);FX.append(T);UX.append(uv);NX.append(nr if nr is not None else np.zeros((len(T),3,3)));MX.append(np.full(len(T),mat));t=np.zeros((len(X),6));t[:,0]=part;t[:,1:1+tag.shape[1]]=tag;TAG.append(t)
w0_head=list(w0['names']).index('Head')
PT={};NC=72
def contour(up,lo,nh):
    """same x on both lids. ccw from the front with x to the viewer's right: starts at the corner of larger x, over the top"""
    up=np.array(sorted(up));lo=np.array(sorted(lo));t=(1-np.cos(np.linspace(0,np.pi,nh+1)))/2;t=.35*np.linspace(0,1,nh+1)+.65*t;x=up[0,0]+(up[-1,0]-up[0,0])*t;u=PI(up[:,0],up[:,1])(x);l=PI(lo[:,0],lo[:,1])(x);C=np.concatenate([np.stack([x,u],1)[::-1],np.stack([x,l],1)[1:-1]]);s=np.r_[np.ones(nh+1),-np.ones(nh-1)];s[[0,nh]]=0;return C,s
ATL={'L':(0,0),'R':(680,0),'M':(0,580)}
for e,part in(('L',1),('R',2)):
    E=EYE[e];c=E['c'];C,sd=contour(E['up'],E['lo'],NC//2)
    # the old eyeball and the ledges behind the lids go too
    cx=V[F].mean(1);ex=(np.abs(cx[:,0]-E['el'][0])<17)&(np.abs(cx[:,2]-1591)<17)&(cx[:,1]>-63.5)&(cx[:,1]<-15)
    gN=np.cross(V[F][:,1]-V[F][:,0],V[F][:,2]-V[F][:,0]);r_=np.linalg.norm(cx-np.array([28. if e=='L' else -31.,-46.4,1591.9]),axis=1);ex=(r_<15.9)&(cx[:,1]>-57.5)&(np.abs(cx[:,0]-XM)>11)
    def yf(B,x,z,D,f,c=c,E=E):
        bx=E['box'];h,w=B['y'].shape;X,Z=np.meshgrid(bx[0]+(np.arange(w)+.5)*MM,bx[3]-(np.arange(h)+.5)*MM);gx=29.5 if e=='L' else -32.5;bad=((X-gx)/15.5)**2+((Z-1590.)/8.6)**2<1;y=gf(fill(np.where(B['y']>1e8,np.nan,B['y']),bad|(B['y']>1e8)),9);E['ys']=y;B=dict(B,ys=y);yo=look(B,'ys',bx[0],bx[3],x,z)[...,0];s=shell(c,x,z);k=ss(D/5.2)
        return np.minimum(s*(1-k)+yo*k,s)
    G=patch(e,C,sd,E['box'],E['el'],yf,None,part,None,[0,.035,.08,.14,.21,.29,.38,.48,.58,.69,.80,.90,1.],ex);PT[e]=G;G['side']=sd;G['C']=C
    X=G['X'];m,n=X.shape[:2];bx=E['box'];ax,ay=ATL[e];uvf=lambda p:atlas(ax+(p[...,0]-bx[0])/MM,ay+(bx[3]-p[...,1])/MM);b0=nv()
    pos=X.reshape(-1,3);tag=np.stack([G['D'].ravel(),np.tile(sd,m),np.tile(C[:,0],m),np.zeros(m*n),np.tile(np.arange(n),m)],1)
    allxz=np.concatenate([V[:,[0,2]],np.zeros((b0-len(V),2)),pos[:,[0,2]]]);TT=np.concatenate([G['T'],G['Z']]);add(pos,TT,uvf(allxz[TT]),part,tag)
    # margin of the lids: goes back to the eyeball; colour of the edge itself
    inn=[];cc=np.array([c[0],c[2]])
    for bk,sh in((.55,.10),(1.9,.55)):
        p=C+nz(C.mean(0)-C)*sh;y=shell(c,C[:,0],C[:,1])+bk;y=np.maximum(y,shell(c,p[:,0],p[:,1],RE)+(.5 if bk>1 else -9));inn.append(np.stack([p[:,0],y,p[:,1]],1))
    b1=nv();I=b1+np.arange(2*n).reshape(2,n);I=np.concatenate([G['idx'][:1],I]);T=[];J=[]
    for i in range(2):
        for j in range(n): k=(j+1)%n;T+=[(I[i,j],I[i,k],I[i+1,k]),(I[i,j],I[i+1,k],I[i+1,j])];J+=[(j,k,k),(j,k,j)]
    edge=G['P'][1]*.6+G['P'][0]*.4;add(np.concatenate(inn),np.array(T),uvf(edge[np.array(J)]),part,np.stack([np.zeros(2*n),np.tile(sd,2),np.tile(C[:,0],2),np.ones(2*n),np.tile(np.arange(n),2)],1))
    print(e,'parche',m*n)
# mouth
L=np.array(MO['line']);nh=34;t=(1-np.cos(np.linspace(0,np.pi,nh+1)))/2;t=.55*np.linspace(0,1,nh+1)+.45*t;x=L[0,0]+(L[-1,0]-L[0,0])*t;zl=PI(L[:,0],L[:,1]);C=np.concatenate([np.stack([x,zl(x)],1)[::-1],np.stack([x,zl(x)],1)[1:-1]]);sd=np.r_[np.ones(nh+1),-np.ones(nh-1)];sd[[0,nh]]=0;n=len(C)
def ym(B,x,z,D,f):
    bx=MO['box'];y=B['y'];B=dict(B,ys=gf(fill(np.where(y>1e8,np.nan,y),y>1e8),4));o=look(B,'ys',bx[0],bx[3],x,z)[...,0];return o+.9*np.exp(-(D/.9)**2)
# contour of a slit: rays must leave it up or down, not sideways
C2=C.copy();C2[:,1]+=sd*.02
G=patch('M',C2,sd,MO['box'],MO['el'],ym,None,3,None,[0,.045,.10,.17,.25,.34,.44,.55,.67,.79,.90,1.],slit=True);PT['M']=G;G['X'][0][:,2]=C[:,1];G['P'][0]=C;G['side']=sd;G['C']=C;X=G['X'];m=X.shape[0];bx=MO['box'];ax,ay=ATL['M'];uvm=lambda p:atlas(ax+(p[...,0]-bx[0])/MM,ay+(bx[3]-p[...,1])/MM);b0=nv();pos=X.reshape(-1,3)
allxz=np.concatenate([V[:,[0,2]],np.zeros((b0-len(V),2)),pos[:,[0,2]]]);TT=np.concatenate([G['T'],G['Z']]);add(pos,TT,uvm(allxz[TT]),3,np.stack([G['D'].ravel(),np.tile(sd,m),np.tile(C[:,0],m),np.zeros(m*n),np.tile(np.arange(n),m)],1))
def sw(px,py): return atlas(np.array(px,float),np.array(py,float))
# inside of the lips, then the cavity. swatches in the atlas: x 1400..2047, y 560..1023
ce=np.clip(1-((C[:,0]-XM)/23.5)**2,0,1)**.5;I=[G['idx'][0]];y0=X[0][:,1];T=[];U=[]
lay=[(1.6,1.0,.12),(4.2,3.6,.40),(7.5,7.5,.75),(16,10,1.),(34,8,1.)]   # back mm, up/down mm
pts=[];tg=[]
for bk,ud,fr in lay: xx=XM+(C[:,0]-XM)*(1-.10*fr)+0;pts.append(np.stack([xx,y0+bk,C[:,1]+sd*ud*ce],1));tg.append(np.stack([np.zeros(n),sd,C[:,0],np.full(n,fr),np.arange(n)],1))
b1=nv();II=np.concatenate([I[0][None],b1+np.arange(len(lay)*n).reshape(-1,n)]);sx=lambda i:1420+i*90
for i in range(len(lay)):
    for j in range(n): k=(j+1)%n;T+=[(II[i,j],II[i,k],II[i+1,k]),(II[i,j],II[i+1,k],II[i+1,j])];a,b=sx(i),sx(i+1);ya,yb=600+j*3.0,600+(j+1)*3.0;U+=[sw([a,a,b],[ya,yb,yb]),sw([a,b,b],[ya,yb,ya])]
cb=b1+len(lay)*n;pts.append(np.array([[XM,y0.mean()+36,1524.]]));tg.append(np.array([[0,0,XM,1.,0]]))
for j in range(n): k=(j+1)%n;T.append((II[-1,j],II[-1,k],cb));U.append(sw([sx(5)]*3,[700,710,705]))
add(np.concatenate(pts),np.array(T),np.array(U),4,np.concatenate(tg))
# teeth: arch of strips with a small relief per tooth
WT=[8.3,6.6,7.6,6.9,6.8,9.5];
def teeth(up,part):
    w=np.array(WT)*(1. if up else .82);ed=np.r_[0,np.cumsum(w)];a=[];tot=ed[-1]
    s=np.unique(np.concatenate([np.linspace(ed[i],ed[i+1],7) for i in range(6)]));s=np.r_[-s[:0:-1],s];arch=(23.5 if up else 21.5),(38. if up else 36.)   # half width, depth
    # arc length along an ellipse-like arch
    th=np.linspace(0,np.pi/2*.98,400);ax_=arch[0]*np.sin(th);ay_=arch[1]*(1-np.cos(th));l=np.r_[0,np.cumsum(np.hypot(np.diff(ax_),np.diff(ay_)))];X=np.sign(s)*np.interp(np.abs(s),l,ax_);Y=np.interp(np.abs(s),l,ay_);tx=np.gradient(X);ty=np.gradient(Y);N=nz(np.stack([ty,-tx],1))*1.
    k=np.searchsorted(ed,np.abs(s)+1e-6,side='right')-1;k=np.clip(k,0,5);f=(np.abs(s)-ed[k])/w[k];edge=np.minimum(f,1-f);bul=.75*np.clip(edge/.16,0,1)**.5-.75;hh=(np.array([10,9,10,9,8.5,8]) if up else np.array([8.5,8.7,9.5,8.5,8,7.5]))[k];rnd=.55*(1-np.clip(edge/.13,0,1))**2+(.5 if up else .2)*np.where(k==1,1,0)
    fy=-76.4 if up else -74.2;zt=1523.4 if up else 1524.6;rows=[];sg=1 if up else -1;q=[]
    for r,(hz,out) in enumerate(((-.0,-1.1),(.02,0.),(.35,.35),(.75,.25),(1.,-.25),(1.35,.5),(2.1,.3)) if up else ((-.0,-1.1),(.02,0.),(.35,.3),(.75,.1),(1.,-.5),(1.2,-.9),(1.5,-2.5))):
        z=zt+sg*(rnd*(1 if hz<.3 else 0)+hz*hh);o=out+(bul if hz<.99 else 0)*(1 if hz<.8 else .8);rows.append(np.stack([XM+X+N[:,0]*o,fy+Y+N[:,1]*o,z],1));q.append(hz)
    P=np.array(rows);m,n=P.shape[:2];b=nv();i_=b+np.arange(m*n).reshape(m,n);T=[];U=[];tu=lambda j:868+(s[j]/tot*.5+.5)*520;tv=lambda r:(600 if up else 800)+min(q[r],2.1)*80+4
    for r in range(m-1):
        for j in range(n-1):
            a,b_,c_,d_=i_[r,j],i_[r,j+1],i_[r+1,j+1],i_[r+1,j];tt=[(a,b_,c_),(a,c_,d_)];uu=[sw([tu(j),tu(j+1),tu(j+1)],[tv(r),tv(r),tv(r+1)]),sw([tu(j),tu(j+1),tu(j)],[tv(r),tv(r+1),tv(r+1)])]
            T+=tt if up else [t_[::-1] for t_ in tt];U+=uu if up else [u_[::-1] for u_ in uu]
    add(P.reshape(-1,3),np.array(T),np.array(U),part,np.zeros((m*n,1)));return s,tot
su,tot=teeth(True,7);sl,totl=teeth(False,8)
# tongue
gx,gy=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,9));tx=XM+gx*15*(1-.35*(1-gy)**3)*np.sqrt(np.clip(1-(1-gy)**4*.9,0,1));ty=-71+gy*34;tz=1517.5+3.0*np.sqrt(np.clip(1-gx**2*.9,0,1))*ss(gy*4+.3)+3*gy;b=nv();i_=b+np.arange(81).reshape(9,9);T=[];U=[]
for r in range(8):
    for j in range(8): a,b_,c_,d_=i_[r,j],i_[r,j+1],i_[r+1,j+1],i_[r+1,j];T+=[(a,b_,c_),(a,c_,d_)];u=lambda j,r:(1420+j*12,930+r*10);U+=[sw([u(j,r)[0],u(j+1,r)[0],u(j+1,r+1)[0]],[u(j,r)[1],u(j+1,r)[1],u(j+1,r+1)[1]]),sw([u(j,r)[0],u(j+1,r+1)[0],u(j,r+1)[0]],[u(j,r)[1],u(j+1,r+1)[1],u(j,r+1)[1]])]
add(np.stack([tx,ty,tz],-1).reshape(-1,3),np.array(T),np.array(U),9,np.zeros((81,1)))
# eyeballs: poles at the front; azimuthal map, 512 px for 200 degrees
for e,part in(('L',10),('R',11)):
    c=np.array(EYE[e]['c']);ths=np.radians([6,13,19,23.5,29,38,50,64,80,98]);M_=28;ph=np.arange(M_)*2*np.pi/M_;P=[c+[0,-RE,0]];uvp=[(1400+256,256)]
    for th in ths:
        bump=.35*np.clip(1-(np.degrees(th)/25)**2,0,None)   # cornea
        for p in ph: P.append(c+(RE+bump)*np.array([np.sin(th)*np.cos(p),-np.cos(th),np.sin(th)*np.sin(p)]));uvp.append((1656+np.degrees(th)/100*250*np.cos(p),256-np.degrees(th)/100*250*np.sin(p)))
    P[0]=c+[0,-RE-.35,0];b=nv();T=[(0,1+j,1+(j+1)%M_) for j in range(M_)]
    for r in range(len(ths)-1):
        for j in range(M_): a,b_=1+r*M_+j,1+r*M_+(j+1)%M_;T+=[(a,a+M_,b_+M_),(a,b_+M_,b_)]
    T=np.array(T);uvp=np.array(uvp);h=np.zeros((len(P),SW.shape[1]));add(np.array(P),T+b,atlas(uvp[T][...,0],uvp[T][...,1]),part,np.zeros((len(P),1)),w=h)
FX[0]=F[keep];UX[0]=UV[keep];NX[0]=NR[keep];MX[0]=np.zeros(keep.sum(),int)
V=np.concatenate(VX);SW=np.concatenate(WX);F=np.concatenate(FX);UV=np.concatenate(UX);NR=np.concatenate(NX);MT=np.concatenate(MX);TG=np.concatenate(TAG)
us=np.unique(F);rm=np.full(len(V),-1);rm[us]=np.arange(len(us));V,SW,TG=V[us],SW[us],TG[us];F=rm[F];print('vertices sin uso',len(rm)-len(us))
ok=np.linalg.norm(np.cross(V[F][:,1]-V[F][:,0],V[F][:,2]-V[F][:,0]),axis=1)>1e-9;print('triangulos nulos',(~ok).sum())
np.savez(W_+'build.npz',V=V,SW=SW,F=F,UV=UV,NR=NR,MT=MT,TG=TG,wn=w0['names'],eyeL=EYE['L']['c'],eyeR=EYE['R']['c'],ok=ok,CL=PT['L']['C'],CR=PT['R']['C'],CM=PT['M']['C'],sL=PT['L']['side'],sR=PT['R']['side'],sM=PT['M']['side'],su=su,tot=tot,sl=sl,totl=totl)
import pickle;pickle.dump({k:dict(B=PT[k]['B'],box=(EYE[k]['box'] if k in EYE else MO['box']),at=ATL[k],C=PT[k]['C']) for k in PT},open(W_+'bakes.pkl','wb'));print('total',len(V),len(F))
