"""search the whole CMU library for long quiet spells: crouched with the feet planted, or standing hugging herself. tr_scan.py"""
import sys,os,glob;sys.path.insert(0,'/home/claude/scripts')
from src import *
from multiprocessing import Pool
idx={l.split('\t')[0]:l.split('\t')[1].strip() for l in open('/home/claude/mocap/cmu_index.txt',errors='replace') if '\t' in l}
def runs(m,mn):
    o=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            if j-i>=mn: o.append((i,j))
            i=j
        else: i+=1
    return o
def go(f):
    k=os.path.basename(f)[:-4]
    try: S=Src(f,heading=np.array([0,-1,0.]))
    except Exception as e: return []
    if S.n<200: return []
    st=max(1,int(S.fps//30));J={a:b[::st] for a,b in S.J.items()};fp=S.fps/st;leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1))
    fl=np.percentile(np.r_[J['Ltoe'][:,2],J['Rtoe'][:,2]],3);hz=(J['hips'][:,2]-fl)/leg;v=lambda a:np.linalg.norm(np.gradient(a,axis=0),axis=1)*fp
    fv=np.maximum(np.maximum(v(J['Lft']),v(J['Rft'])),np.maximum(v(J['Ltoe']),v(J['Rtoe'])));q=(fv<.15);out=[];chest=J['sp3'];lt=unit(J['Lua']-J['Rua'])
    up=unit(J['neck']-J['hips'])[:,2]
    for a,b in runs(q&(hz<.72)&(hz>.12)&(up>.1),int(2*fp)): out.append(('agachada',k,a*st,b*st,round((b-a)/fp,1),round(float(hz[a:b].mean()),2),round(float(np.mean([(J[s+'hand'][a:b,2]-J['head'][a:b,2]).mean() for s in'LR'])),2),round(float(up[a:b].mean()),2),idx.get(k,'')[:60]))
    x=lambda s:((J[s+'hand']-chest)*lt).sum(1);hug=(x('L')<.02)&(x('R')>-.02)&(np.linalg.norm(J['Lhand']-chest,axis=1)<.34)&(np.linalg.norm(J['Rhand']-chest,axis=1)<.34)&(hz>.8)
    for a,b in runs(hug&q,int(1.2*fp)): out.append(('abrazo',k,a*st,b*st,round((b-a)/fp,1),round(float(hz[a:b].mean()),2),round(float(x('L')[a:b].mean()),2),round(float(x('R')[a:b].mean()),2),idx.get(k,'')[:60]))
    return out
if __name__=='__main__':
    F=sorted(glob.glob('/home/claude/mocap/cmu/*.bvh'));print(len(F),flush=True)
    with Pool(2) as p:
        for o in p.imap_unordered(go,F,chunksize=8):
            for r in o: print(*r,sep='|',flush=True)
