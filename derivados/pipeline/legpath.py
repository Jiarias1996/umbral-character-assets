import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from voxel_weights import tri_samples
def solid_grid(V,F,vox):
    pad=3*vox;mn=V.min(0)-pad;mx=V.max(0)+pad;shape=np.ceil((mx-mn)/vox).astype(int)+1
    surf=np.zeros(shape,bool);P=tri_samples(V,F,vox*0.5);ij=np.floor((P-mn)/vox).astype(int);surf[ij[:,0],ij[:,1],ij[:,2]]=True
    surf=ndimage.binary_dilation(surf,iterations=1);lab,_=ndimage.label(~surf);solid=(lab!=lab[0,0,0])|surf
    return solid,mn,shape
def leg_paths(V,F,feet,hub,vox=0.02):
    solid,mn,shape=solid_grid(V,F,vox)
    dt=ndimage.distance_transform_edt(solid)*vox
    idx=-np.ones(shape,np.int64);ids=np.argwhere(solid);idx[tuple(ids.T)]=np.arange(len(ids))
    rows=[];cols=[];w=[]
    cost=1.0/(dt[tuple(ids.T)]+vox)  # prefer medial voxels
    for d in [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)]:
        q=ids+np.array(d);ok=np.all((q>=0)&(q<shape),1);a=idx[tuple(ids[ok].T)];b=idx[tuple(q[ok].T)];g=b>=0
        L=np.linalg.norm(d)*vox;ww=L*(cost[a[g]]+cost[b[g]])/2
        rows.append(a[g]);cols.append(b[g]);w.append(ww)
    r=np.concatenate(rows);c=np.concatenate(cols);ww=np.concatenate(w)
    G=coo_matrix((np.r_[ww,ww],(np.r_[r,c],np.r_[c,r])),shape=(len(ids),len(ids))).tocsr()
    def nearest_id(p):
        ij=np.round((np.asarray(p)-mn)/vox).astype(int);ij=np.clip(ij,0,shape-1)
        if idx[tuple(ij)]>=0: return idx[tuple(ij)]
        d=np.linalg.norm(ids-ij,axis=1);return int(np.argmin(d))
    h=nearest_id(hub);dist,pred=dijkstra(G,indices=h,return_predecessors=True)
    paths=[]
    for f in feet:
        n=nearest_id(f);path=[]
        while n!=h and n>=0: path.append(n);n=pred[n]
        path.append(h)
        P=mn+ids[np.array(path)]*vox
        paths.append(P)   # from foot to hub
    return paths
def joints_from_path(P,body_z_exit,ankle_h):
    """P from foot to hub. hip = first point (from foot) above body_z_exit or closest to hub region; knee = max deviation; ankle = point at height ankle_h"""
    # smooth
    from scipy.ndimage import uniform_filter1d
    Ps=uniform_filter1d(P,size=5,axis=0,mode='nearest')
    hip_i=next((i for i,p in enumerate(Ps) if p[2]>=body_z_exit),len(Ps)-1)
    seg=Ps[:hip_i+1]
    ank_i=next((i for i,p in enumerate(seg) if p[2]>=ankle_h),1)
    a=seg[ank_i];h=seg[-1];ab=h-a
    t=np.clip(((seg-a)@ab)/(ab@ab),0,1);dev=np.linalg.norm(seg-(a+t[:,None]*ab),axis=1)
    k_i=ank_i+int(np.argmax(dev[ank_i:])) if len(dev)>ank_i else ank_i
    return dict(hip=h,knee=seg[k_i],ankle=a,foot=Ps[0],dev=float(dev.max()))
