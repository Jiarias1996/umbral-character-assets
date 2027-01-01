"""small software rasteriser for orthographic front bakes of the face (x right = her left, z up; the viewer is at -Y)"""
import numpy as np
def raster(P2,Z,A,w,h):
    """P2 [n,3,2] pixel coords, Z [n,3] depth (smaller wins), A [n,3,k] corner attributes -> image [h,w,k], depth, tri id"""
    k=A.shape[2];im=np.zeros((h,w,k),np.float32);dz=np.full((h,w),1e9,np.float32);ti=np.full((h,w),-1,np.int32)
    for i in range(len(P2)):
        p=P2[i];x0=max(int(np.floor(p[:,0].min()-.5)),0);x1=min(int(np.ceil(p[:,0].max()+.5)),w-1);y0=max(int(np.floor(p[:,1].min()-.5)),0);y1=min(int(np.ceil(p[:,1].max()+.5)),h-1)
        if x1<x0 or y1<y0: continue
        a,b,c=p;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-12: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den;t=1-u-v;e=-1e-6
        m=(u>=e)&(v>=e)&(t>=e)
        if not m.any(): continue
        z=u*Z[i,0]+v*Z[i,1]+t*Z[i,2];s=(slice(y0,y1+1),slice(x0,x1+1));m&=z<dz[s]
        dz[s]=np.where(m,z,dz[s]);ti[s]=np.where(m,i,ti[s]);q=u[...,None]*A[i,0]+v[...,None]*A[i,1]+t[...,None]*A[i,2];im[s]=np.where(m[...,None],q,im[s])
    return im,dz,ti
def samp(im,uv):
    """bilinear, blender image rows bottom-up"""
    h,w=im.shape[:2];x=uv[...,0]*w-.5;y=uv[...,1]*h-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);f=(x-x0)[...,None];g=(y-y0)[...,None];a=lambda i,j:im[np.clip(j,0,h-1),np.clip(i,0,w-1)]
    return a(x0,y0)*(1-f)*(1-g)+a(x0+1,y0)*f*(1-g)+a(x0,y0+1)*(1-f)*g+a(x0+1,y0+1)*f*g
