import numpy as np,bmesh
from mathutils import Vector
def _comps(bm,co,sel):
    sel=set(sel);seen=set();out=[]
    for i in sel:
        if i in seen:continue
        st=[i];seen.add(i);cc=[]
        while st:
            j=st.pop();cc.append(j)
            for e in bm.verts[j].link_edges:
                k=e.other_vert(bm.verts[j]).index
                if k in sel and k not in seen: seen.add(k);st.append(k)
        out.append(np.array(cc))
    return out
def detect_hand(m,lm,side,H):
    sg=1 if side=='Left' else -1
    d=lm[side];wx=sg*d['wrist'][0];tipx=sg*d['tip'][0];az=d['wrist'][2];hl=tipx-wx
    bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
    co=np.array([v.co[:] for v in bm.verts]);xs=sg*co[:,0]
    zone=np.abs(co[:,2]-az)<0.10*H
    # scan cuts, record comps
    best=None;thumb=None
    for f in np.linspace(0.30,0.92,32):
        cut=wx+f*hl;cs=[c for c in _comps(bm,co,np.where(zone&(xs>cut))[0]) if len(c)>8]
        info=[(c,co[c][:,1].mean(),xs[c].max()) for c in cs]
        # thumb candidate: front-most comp whose tip is well short of hand tip
        if thumb is None and len(info)>=2:
            fr=min(info,key=lambda r:r[1])
            if fr[2]<tipx-0.035*hl*4 and fr[1]<min(r[1] for r in info if r is not fr): thumb=(cut,fr[0])
        longf=[r for r in info if r[2]>tipx-0.04*H*0.9 and (thumb is None or not np.array_equal(np.sort(r[0]),np.sort(thumb[1])))]
        if best is None or len(longf)>len(best[1]) : best=(cut,longf)
    bm.free()
    fingers=[]
    longf=sorted(best[1],key=lambda r:r[1])
    nm4=['Index','Middle','Ring','Little'][:len(longf)] if len(longf)==4 else (['Index','Middle','Ring','Little'][:len(longf)])
    for nm,(c,cy,cx) in zip(nm4,longf):
        p=co[c];px=sg*p[:,0]
        tipc=p[px>px.max()-0.004].mean(0)
        basec=p[px<px.min()+0.004].mean(0)
        ax=tipc-basec;ax/=np.linalg.norm(ax)
        if abs(ax[0])<0.8: ax=np.array([sg,0,-0.25]);ax/=np.linalg.norm(ax)
        ftipx=px.max();knx=ftipx-0.47*hl
        kn=tipc+ax*((sg*knx-tipc[0])/ax[0])
        sl=zone&(np.abs(xs-knx)<0.006)&(np.abs(co[:,1]-kn[1])<0.008)
        if sl.sum()>=2: kn[2]=(co[sl,2].min()+co[sl,2].max())/2
        sl=zone&(np.abs(xs-(sg*tipc[0]-0.012))<0.005)&(np.abs(co[:,1]-tipc[1])<0.008)
        if sl.sum()>=2: tipc[2]=(co[sl,2].min()+co[sl,2].max())/2
        pts=[kn,kn+(tipc-kn)*0.45,kn+(tipc-kn)*0.75,tipc]
        fingers.append((nm,[np.array(q) for q in pts]))
    if thumb:
        p=co[thumb[1]];wc=np.array([sg*wx,d['wrist'][1],az])
        tip=p[np.argmax(np.linalg.norm(p-wc,axis=1))]
        base=np.array([sg*(wx+0.08*hl),p[:,1].mean()*0.5+d['wrist'][1]*0.5,az-0.02*hl])
        pts=[base,base+(tip-base)*0.42,base+(tip-base)*0.72,tip]
        fingers.insert(0,('Thumb',[np.array(q) for q in pts]))
    return fingers
def finger_weights(co,W,vg,side,fingers,lm,H,segnames):
    sg=1 if side=='Left' else -1
    d=lm[side];wx=sg*d['wrist'][0];hand=vg[side+'Hand']
    xs=sg*co[:,0];region=(xs>wx)&(np.abs(co[:,2]-d['wrist'][2])<0.12*H)&(W[:,hand]>0.3)
    ids=np.where(region)[0];q=co[ids]
    best_d=np.full(len(ids),1e9);best_f=-np.ones(len(ids),int);best_t=np.zeros(len(ids));best_s=np.zeros(len(ids),int)
    for fi,(nm,P) in enumerate(fingers):
        for si in range(3):
            a,b=P[si],P[si+1];ab=b-a;t=((q-a)@ab)/(ab@ab)
            tc=np.clip(t,0 if si>0 else -0.35,1)
            dv=q-(a+tc[:,None]*ab);dist=np.sqrt(dv[:,0]**2+dv[:,1]**2+(0.3*dv[:,2])**2)
            # penalize points before the knuckle that are far (palm)
            if si==0: dist=dist+np.where(t<0,(-t)*np.linalg.norm(ab)*1.5,0)
            upd=dist<best_d;best_d[upd]=dist[upd];best_f[upd]=fi;best_t[upd]=t[upd];best_s[upd]=si
    blend=0.2
    for k,vi in enumerate(ids):
        fi=best_f[k];si=best_s[k];t=best_t[k]
        if best_d[k]>0.03*H: continue
        nm,_=fingers[fi];segs=[vg[f'{side}{nm}{s}'] for s in segnames[nm]]
        w=np.zeros(W.shape[1])
        if si==0 and t<blend:
            a=np.clip((t+blend)/(2*blend),0,1)
            if nm=='Thumb': a=np.clip((t+0.35)/0.6,0,1)
            w[segs[0]]=a;w[hand]=1-a
        elif t<blend and si>0: a=(t+blend)/(2*blend);w[segs[si]]=a;w[segs[si-1]]=1-a
        elif t>1-blend and si<2: a=(t-(1-blend))/(2*blend);w[segs[si]]=1-a;w[segs[si+1]]=a
        else: w[segs[si]]=1
        # keep any remaining forearm influence from body solve proportional
        W[vi]=w*W[vi,hand]+np.where(np.arange(W.shape[1])==hand,0,W[vi])*(np.arange(W.shape[1])!=hand)*0
        W[vi]=w if W[vi].sum()<0.5 else W[vi]/W[vi].sum()
    return W
