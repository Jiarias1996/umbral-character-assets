"""mu_ver.py out.jpg step 'take:a:b:view' ...  raw captures on the skin of 01 (floor: lowest toe)"""
import sys,os;from mu_lib import *;import mu_viz
sk=mu_viz.Skin('01');rows=[];st=int(sys.argv[2])
for a in sys.argv[3:]:
    k,x,y,v=a.split(':');x,y=int(x),int(y)
    S=Src(f'/home/claude/mocap/cmu/{k}.bvh',heading=np.array([0,-1,0.]));n=S.n;y=min(y,n-3)
    t=take(k,x,y,(x,min(x+40,y)),face=x,hz=12);H=FK(t['G'],t['P'],np.zeros((len(t['G']),3)));rows.append((k,sk,t['G'],H,list(range(0,y-x,st)),v));print(k,n)
mu_viz.strip(sys.argv[1],rows,sz=(130,130))
