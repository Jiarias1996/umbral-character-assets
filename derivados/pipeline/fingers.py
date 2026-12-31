import numpy as np,bmesh
from mathutils import Vector
def finger_chains(m,lm,side,H):
    """Detect finger chains on welded mesh m. Returns list of (name,[joint points]) ordered thumb..little."""
    sg=1 if side=='Left' else -1
    d=lm[side];wx=sg*d['wrist'][0];tip=sg*d['tip'][0];az=d['wrist'][2]
    bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
    co=np.array([v.co[:] for v in bm.verts]);xs=sg*co[:,0]
    def comps(cut):
        sel=set(i for i in np.where((xs>cut)&(np.abs(co[:,2]-az)<0.12*H))[0])
        seen=set();out=[]
        for i in sel:
            if i in seen:continue
            st=[i];seen.add(i);cc=[]
            while st:
                j=st.pop();cc.append(j)
                for e in bm.verts[j].link_edges:
                    k=e.other_vert(bm.verts[j]).index
                    if k in sel and k not in seen: seen.add(k);st.append(k)
            out.append(np.array(cc))
        return [c for c in out if len(c)>25]
    best=None
    for f in np.linspace(0.30,0.70,17):
        cut=wx+f*(tip-wx);cs=comps(cut)
        if len(cs)==4 or len(cs)==5:
            best=(cut,cs);break
    if best is None: return None,None
    cut,cs=best
    # thumb: component whose centroid is most forward (-y) and whose base is nearest the wrist; if only 4 comps, thumb is fused -> find thumb separately
    info=[]
    for c in cs:
        p=co[c];info.append(dict(idx=c,cy=p[:,1].mean(),xmin=(sg*p[:,0]).min(),xmax=(sg*p[:,0]).max()))
    info.sort(key=lambda r:r['cy'])  # front (-y) first: thumb, index, middle, ring, little
    names=['Thumb','Index','Middle','Ring','Little']
    if len(info)==4:
        names=names[1:]
    chains=[]
    for nm,r in zip(names,info):
        p=co[r['idx']]
        # principal axis
        c0=p.mean(0);u,s,vt=np.linalg.svd(p-c0);ax=vt[0]
        if np.dot(ax,[sg,0,0])<0: ax=-ax
        t=(p-c0)@ax;tmin,tmax=t.min(),t.max()
        tip_pt=c0+ax*tmax
        if nm=='Thumb':
            base=c0+ax*tmin-ax*0.02*H  # extend into palm (metacarpal)
            L=np.linalg.norm(tip_pt-base);pts=[base+ (tip_pt-base)*f for f in (0,0.38,0.70,1.0)]
        else:
            base=c0+ax*tmin-ax*0.012*H   # knuckle slightly inside palm
            L=np.linalg.norm(tip_pt-base);pts=[base+(tip_pt-base)*f for f in (0,0.45,0.75,1.0)]
        # center points vertically/laterally within finger cross-section
        chains.append((nm,[Vector(q) for q in pts],r['idx']))
    bm.free()
    return chains,cut

def thumb_chain(m,lm,side,H,chains,cut):
    sg=1 if side=='Left' else -1
    d=lm[side];wx=sg*d['wrist'][0];az=d['wrist'][2]
    bm=bmesh.new();bm.from_mesh(m.data);bm.verts.ensure_lookup_table()
    co=np.array([v.co[:] for v in bm.verts]);xs=sg*co[:,0]
    idx_index=[c for c in chains if c[0]=='Index'][0][2]
    yfront=co[idx_index][:,1].min()
    hand=(xs>wx+0.01*H)&(xs<cut+0.02*H)&(np.abs(co[:,2]-az)<0.08*H)
    hy=co[hand][:,1]
    sel=set(np.where(hand&(co[:,1]<yfront-0.004*H))[0])
    seen=set();best=[]
    for i in sel:
        if i in seen:continue
        st=[i];seen.add(i);cc=[]
        while st:
            j=st.pop();cc.append(j)
            for e in bm.verts[j].link_edges:
                k=e.other_vert(bm.verts[j]).index
                if k in sel and k not in seen: seen.add(k);st.append(k)
        if len(cc)>len(best): best=cc
    bm.free()
    if len(best)<20: return None
    p=co[best]
    palm_c=np.array([sg*(wx+0.03*H),co[hand][:,1].mean(),az])
    dist=np.linalg.norm(p-palm_c,axis=1);tip=p[np.argmax(dist)]
    base=np.array([sg*(wx+0.012*H),(co[hand][:,1].mean()+yfront)/2,az-0.004*H])
    pts=[base+(tip-base)*f for f in (0,0.40,0.72,1.0)]
    # verts belonging to thumb: the component plus hand verts closer to thumb axis than to palm center beyond first joint
    return ('Thumb',[Vector(q) for q in pts],np.array(best))
