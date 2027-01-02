import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def tri_samples(V,F,step):
    pts=[V]
    A=V[F[:,0]];B=V[F[:,1]];C=V[F[:,2]]
    L=np.maximum(np.linalg.norm(B-A,axis=1),np.linalg.norm(C-A,axis=1))
    n=np.clip(np.ceil(L/step).astype(int),1,40)
    for k in np.unique(n):
        s=n==k
        u,v=np.meshgrid(np.linspace(0,1,k+1),np.linspace(0,1,k+1));msk=(u+v)<=1;u=u[msk];v=v[msk]
        P=A[s,None,:]+(B[s]-A[s])[:,None,:]*u[None,:,None]+(C[s]-A[s])[:,None,:]*v[None,:,None]
        pts.append(P.reshape(-1,3))
    return np.concatenate(pts)
def geodesic_weights(V,F,bones,vox=0.008,alpha=0.5,lam=3.5,maxinf=4,exclude=None):
    """bones: list of (name,head,tail). Returns W (N,len(bones))."""
    pad=3*vox;mn=V.min(0)-pad;mx=V.max(0)+pad
    shape=np.ceil((mx-mn)/vox).astype(int)+1
    surf=np.zeros(shape,bool)
    P=tri_samples(V,F,vox*0.5);ij=np.floor((P-mn)/vox).astype(int);surf[ij[:,0],ij[:,1],ij[:,2]]=True
    surf=ndimage.binary_dilation(surf,iterations=1)
    outside=~surf;lab,_=ndimage.label(outside);ext=lab[0,0,0]
    solid=(lab!=ext)  # surface + interior
    solid=ndimage.binary_closing(solid,iterations=1)|surf
    idx=-np.ones(shape,np.int64);ids=np.argwhere(solid);idx[tuple(ids.T)]=np.arange(len(ids))
    # 26-neighborhood graph
    rows=[];cols=[];wts=[]
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for dz in (-1,0,1):
                if (dx,dy,dz)<=(0,0,0): continue
                d=np.sqrt(dx*dx+dy*dy+dz*dz)*vox
                q=ids+np.array([dx,dy,dz]);ok=np.all((q>=0)&(q<shape),1)
                a=idx[tuple(ids[ok].T)];b=idx[tuple(q[ok].T)];g=b>=0
                rows.append(a[g]);cols.append(b[g]);wts.append(np.full(g.sum(),d))
    r=np.concatenate(rows);c=np.concatenate(cols);w=np.concatenate(wts)
    G=coo_matrix((np.r_[w,w],(np.r_[r,c],np.r_[c,r])),shape=(len(ids),len(ids))).tocsr()
    # vertex -> nearest solid voxel
    vij=np.clip(np.round((V-mn)/vox).astype(int),0,shape-1)
    vid=idx[tuple(vij.T)]
    if (vid<0).any():
        dist,inds=ndimage.distance_transform_edt(~solid,return_indices=True)
        bad=vid<0;q=vij[bad];nn=inds[:,q[:,0],q[:,1],q[:,2]].T;vid[bad]=idx[tuple(nn.T)]
    D=np.zeros((len(V),len(bones)))
    for bi,(name,h,t) in enumerate(bones):
        h=np.asarray(h);t=np.asarray(t);n=max(2,int(np.linalg.norm(t-h)/(vox*0.5)))
        seg=h+(t-h)*np.linspace(0,1,n)[:,None];sij=np.round((seg-mn)/vox).astype(int);sid=idx[tuple(np.clip(sij,0,shape-1).T)];sid=np.unique(sid[sid>=0])
        if len(sid)==0:
            # bone outside volume: nearest solid
            dist,inds=ndimage.distance_transform_edt(~solid,return_indices=True)
            nn=inds[:,sij[:,0].clip(0,shape[0]-1),sij[:,1].clip(0,shape[1]-1),sij[:,2].clip(0,shape[2]-1)].T;sid=np.unique(idx[tuple(nn.T)])
        dd=dijkstra(G,indices=sid,min_only=True)
        D[:,bi]=dd[vid]
    D[~np.isfinite(D)]=1e3
    D=np.maximum(D,vox)
    W=((1-alpha)*D+alpha*D*D/0.1)**(-lam)
    if exclude is not None: W[exclude]=0
    # keep top maxinf
    order=np.argsort(-W,1);mask=np.zeros_like(W,bool);np.put_along_axis(mask,order[:,:maxinf],True,1);W[~mask]=0
    W/=W.sum(1,keepdims=True)
    return W,D
def smooth_weights(W,F,iters=4,amt=0.5,locked=None):
    N=len(W)
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];e=np.r_[e,e[:,::-1]]
    A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(N,N)).tocsr();A.data[:]=1
    deg=np.asarray(A.sum(1)).ravel();deg[deg==0]=1
    for _ in range(iters):
        M=(A@W)/deg[:,None];Wn=W*(1-amt)+M*amt
        if locked is not None: Wn[locked]=W[locked]
        W=Wn
    return W
