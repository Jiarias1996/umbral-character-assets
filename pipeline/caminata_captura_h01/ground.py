"""foot sliding and floor penetration on the skinned boots, 120 Hz"""
import numpy as np,sys,json
d=np.load(sys.argv[1]);r=np.load('/home/claude/work/rig.npz');N=[str(x) for x in r['names']];V=r['v'];W=r['W'];W=W/W.sum(1,keepdims=True);RR=r['R'];RH=r['head'];n=len(d['G']);out={}
ev=json.loads(str(d['ev']));L=n-1
for s in('Left','Right'):
    k=W[:,[N.index(s+'Foot'),N.index(s+'Toes')]].sum(1)>.5;v=V[k];w=W[k];P=[]
    for f in range(n):
        A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);P.append(np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',w,A),v)+w@t)
    P=np.array(P);z=P[:,:,2];flat=np.zeros(L,bool)
    sp=np.linalg.norm(np.diff(P[:,:,:2],axis=0),axis=2)*1000;con=(z[:-1]<.004)&(z[1:]<.004);sl=np.where(con,sp,0).max(1);st=[]
    for i0,ff,ho,ln in ev[s[0]]:
        k_=[(i0+ff+q)%n for q in range(ho-ff) if i0+ff+q<n-1]
        if len(k_)>5: c=P[k_][:,v[:,2]<.02].mean(1);st.append(float(np.linalg.norm(c[-1,:2]-c[0,:2])*1000))
    out[s]=dict(top=[(int(i),round(float(sl[i]),1)) for i in np.argsort(-sl)[:6]],p95=float(np.percentile(sl[sl>0],95)),min_z_mm=float(z.min()*1000),max_slip_mm_per_frame_on_contact=float(sl.max()),drift_flat_foot_mm=st,min_swing_clear_mm=None)
print(json.dumps(out,indent=1))
