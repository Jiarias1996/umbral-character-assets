"""basic sanity measure of CMU takes. an_medir.py out.json take ...   (m, s, 120 Hz)"""
import sys,json;sys.path.insert(0,'/home/claude/scripts')
from src import *
from scipy.ndimage import gaussian_filter1d as gf
out={}
for q in sys.argv[2:]:
    try: S=Src(f'/home/claude/mocap/cmu/{q}.bvh',heading=np.array([0,-1,0.]))
    except Exception as e: out[q]=dict(error=str(e)[:80]);print(q,'ERROR',str(e)[:80]);continue
    J=S.J;fp=S.fps;h=J['hips'];K=['head','Lhand','Rhand','Lft','Rft','Lsh','Rsh','Lfa','Rfa'];fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),5)
    v=np.linalg.norm(np.gradient(gf(h,12,axis=0)[:,:2],axis=0),axis=1)*fp;lt=gf(J['Lth']-J['Rth'],8,axis=0);y=np.degrees(np.unwrap(np.arctan2(lt[:,1],lt[:,0])))
    ns={k:float(np.sqrt(np.mean((J[k]-gf(J[k],3,axis=0))[6:-6]**2))*1000) for k in K};st={k:float(np.linalg.norm(np.diff(J[k],axis=0),axis=1).max()*100) for k in K}
    d=dict(cuadros=int(S.n),dur_s=round(S.n/fp,1),cadera_m=[round(float(x-fl),2) for x in(h[:,2].min(),np.median(h[:,2]),h[:,2].max())],cabeza_min_m=round(float(J['head'][:,2].min()-fl),2),mano_min_m=round(float(min(J['Lhand'][:,2].min(),J['Rhand'][:,2].min())-fl),2),mano_max_m=round(float(max(J['Lhand'][:,2].max(),J['Rhand'][:,2].max())-fl),2),vel_med=round(float(np.median(v)),2),vel_max=round(float(np.percentile(v,98)),2),recorrido_m=round(float(np.linalg.norm(h[-1,:2]-h[0,:2])),2),giro_neto=round(float(y[-1]-y[0])),ruido_mm=round(max(ns.values()),1),salto_max_cm=round(max(st.values()),1),salto_en=max(st,key=st.get),desde_tpose=bool(ang(J['Lfa'][0]-J['Lua'][0],J['Rfa'][0]-J['Rua'][0])>150))
    out[q]=d;print(q,d['dur_s'],'s cad',d['cadera_m'],'cabmin',d['cabeza_min_m'],'mano',d['mano_min_m'],d['mano_max_m'],'v',d['vel_med'],d['vel_max'],'rec',d['recorrido_m'],'giro',d['giro_neto'],'ruido',d['ruido_mm'],'salto',d['salto_max_cm'],d['salto_en'],'T' if d['desde_tpose'] else '')
json.dump(out,open(sys.argv[1],'w'),indent=1)
