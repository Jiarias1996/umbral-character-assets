"""Minimal BVH reader + forward kinematics (numpy). Positions in metres, Y-up as in the files."""
import numpy as np
def _ax(a,d):
    r=np.radians(d);c,s=np.cos(r),np.sin(r);o=np.ones_like(c);z=np.zeros_like(c)
    M={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[a]
    return np.moveaxis(np.array(M),(0,1),(-2,-1))
class BVH:
    def __init__(s,path,scale):
        L=open(path).read().split('\n');s.names=[];s.par=[];off=[];s.ch=[];st=[];i=0;s.ends={}
        while True:
            t=L[i].split();i+=1
            if not t: continue
            if t[0] in('ROOT','JOINT'):
                s.names.append(t[1]);s.par.append(st[-1] if st else -1);st.append(len(s.names)-1);off.append(None);s.ch.append([]);end=False
            elif t[0]=='End': end=True;st.append(-9)
            elif t[0]=='OFFSET':
                v=np.array(t[1:4],float)*scale
                if st[-1]==-9: s.ends[s.names[st[-2]]]=v
                else: off[st[-1]]=v
            elif t[0]=='CHANNELS': s.ch[st[-1]]=t[2:]
            elif t[0]=='}': st.pop()
            elif t[0]=='MOTION': break
        n=int(L[i].split()[1]);s.dt=float(L[i+1].split()[2]);s.fps=round(1/s.dt)
        D=np.array([l.split() for l in L[i+2:i+2+n] if l.strip()],float);s.off=np.array(off);s.n=len(D);J=len(s.names)
        s.R=np.tile(np.eye(3),(s.n,J,1,1));s.root=np.zeros((s.n,3));k=0
        for j in range(J):
            for c in s.ch[j]:
                if c.endswith('position'):
                    if j==0: s.root[:,'XYZ'.index(c[0])]=D[:,k]*scale
                else: s.R[:,j]=s.R[:,j]@_ax(c[0],D[:,k])
                k+=1
        s.fk()
    def fk(s):
        s.G=np.zeros_like(s.R);s.P=np.zeros((s.n,len(s.names),3))
        for j,p in enumerate(s.par):
            if p<0: s.G[:,j]=s.R[:,j];s.P[:,j]=s.root+ (0 if True else s.off[j])
            else: s.G[:,j]=s.G[:,p]@s.R[:,j];s.P[:,j]=s.P[:,p]+np.einsum('nij,j->ni',s.G[:,p],s.off[j])
    def i(s,n): return s.names.index(n)
    def p(s,n): return s.P[:,s.i(n)]
    def g(s,n): return s.G[:,s.i(n)]
    def end(s,n): return s.p(n)+np.einsum('nij,j->ni',s.g(n),s.ends[n])
