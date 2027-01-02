import sys,os;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
def human_landmarks(m,H):
    v=verts_np(m);x,y,z=v[:,0],v[:,1],v[:,2]
    L={}
    span=x.max()-x.min();half=span/2
    armmask=np.abs(x)>0.30*span
    arm_z=np.median(z[armmask]);arm_y=np.median(y[armmask])
    # torso half width just below armpit
    band=(z>arm_z-0.12*H)&(z<arm_z-0.08*H)
    tw=np.percentile(np.abs(x[band]),97)
    # thickness profile along arm (right side, +X is character left)
    res={}
    for side,sg in (('Left',1),('Right',-1)):
        xs=sg*x;msk=(xs>tw)&(np.abs(z-arm_z)<0.12*H)
        tip=xs[msk].max()
        bins=np.linspace(tw,tip,60);th=[]
        for a,b in zip(bins[:-1],bins[1:]):
            s=msk&(xs>=a)&(xs<b)
            th.append(np.ptp(z[s]) if s.sum()>5 else np.nan)
        th=np.array(th);cent=(bins[:-1]+bins[1:])/2
        rng=(cent>tw+0.70*(tip-tw))&(cent<tw+0.92*(tip-tw))
        i=np.nanargmin(np.where(rng,th,np.nan));wrist=cent[i]
        sh=tw-0.012*H
        tot=tip-sh;wrist=sh+tot*0.754;elbow=sh+tot*0.422
        sl=msk&(np.abs(xs-wrist)<0.01*H);wz=(z[sl].min()+z[sl].max())/2;wy=(y[sl].min()+y[sl].max())/2
        se=msk&(np.abs(xs-elbow)<0.01*H);ez=(z[se].min()+z[se].max())/2;ey=(y[se].min()+y[se].max())/2
        res[side]=dict(shoulder=(sg*sh,arm_y,arm_z),elbow=(sg*elbow,ey,ez),wrist=(sg*wrist,wy,wz),tip=(sg*tip,wy,wz),clav=(sg*0.025*H,arm_y,arm_z-0.01*H))
    # crotch: lowest z where center gap closes
    # crotch: lowest z where a cross-section segment crosses x=0 (legs join)
    me=m.data;me.calc_loop_triangles()
    tri=np.empty(len(me.loop_triangles)*3,dtype=np.int64);me.loop_triangles.foreach_get('vertices',tri);T=v[tri.reshape(-1,3)]
    crotch=None
    for zz in np.arange(float(os.environ.get('CROTCH_MIN','0.38'))*H,0.62*H,0.003*H):
        zt=T[:,:,2];sel=(zt.min(1)<zz)&(zt.max(1)>zz)
        tt=T[sel];hit=False
        for t in tt:
            pts=[]
            for a,b in ((0,1),(1,2),(2,0)):
                za,zb=t[a,2],t[b,2]
                if (za-zz)*(zb-zz)<0:
                    f=(zz-za)/(zb-za);pts.append(t[a]+(t[b]-t[a])*f)
            if len(pts)==2 and pts[0][0]*pts[1][0]<=0 and abs(pts[0][0]-pts[1][0])<0.05*H: hit=True;break
        if hit: crotch=zz;break
    if os.environ.get('CROTCH_FIX'): crotch=float(os.environ['CROTCH_FIX'])
    hipz=float(os.environ.get('HIPZ',crotch+0.055*H))
    for side,sg in (('Left',1),('Right',-1)):
        def cen(zz,w=0.01*H):
            s=(np.abs(z-zz)<w)&(sg*x>0.005*H)&(np.abs(x)<0.2*H)
            return (np.percentile(x[s],5)+np.percentile(x[s],95))/2,(np.percentile(y[s],5)+np.percentile(y[s],95))/2
        kz=0.285*H;az=0.06*H
        kx,ky=cen(kz);ax,ay=cen(az);hx,hy=cen(crotch-0.04*H)
        fs=(z<0.03*H)&(sg*x>0)&(np.abs(x)<0.2*H)
        toe_y=y[fs].min();heel_y=y[fs].max()
        ball_y=heel_y+(toe_y-heel_y)*0.72
        res[side].update(hip=(sg*min(max(sg*hx*0.95,0.084),0.112),hy,hipz),knee=(kx,ky-0.008*H,kz),ankle=(ax,ay+0.01*H,az),ball=(ax,ball_y,0.018*H),toe=(ax,toe_y,0.015*H),heel=(ax,heel_y,0.0))
    def torso(zz):
        yy=y[(np.abs(z-zz)<0.01*H)&(np.abs(x)<0.12*H)];a,b=np.percentile(yy,3),np.percentile(yy,97);return a+(b-a)*0.58
    # neck: narrowest between arm_z and top
    best=None
    for zz in np.arange(arm_z+0.02*H,0.95*H,0.004*H):
        s=(np.abs(z-zz)<0.004*H)&(np.abs(x)<0.15*H)
        if s.sum()<5: continue
        w=np.ptp(x[s])
        if best is None or w<best[0]: best=(w,zz)
    neckz=float(os.environ.get('NECKZ',best[1]))
    res['spine']=dict(hips=(0,torso(hipz),hipz),spine=(0,torso(hipz+0.07*H),hipz+0.07*H),chest=(0,torso(hipz+0.15*H),hipz+0.15*H),upperchest=(0,torso(arm_z-0.06*H),arm_z-0.06*H),neck=(0,torso(neckz-0.03*H),neckz-0.03*H),head=(0,torso(neckz+0.02*H),neckz+0.02*H),headtop=(0,torso(neckz+0.02*H),H))
    res['meta']=dict(arm_z=arm_z,tw=tw,crotch=crotch,neckz=neckz,span=span)
    return res
if __name__=='__main__':
    reset();m=import_glb(sys.argv[-1]);normalize_height(m,1.70)
    import json;r=human_landmarks(m,1.70);print("LM",json.dumps(r,default=float,indent=0))
