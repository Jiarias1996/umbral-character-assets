import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from polish import *
for f in _v:
    d=np.load(f);G,H=d['G'],d['H'];c=clearance(G,H)
    for s,F in full.items():
        f_,t=I[F+'Foot'],I[F+'Toes'];v,tt=SOLE[s];P=np.einsum('nij,kj,vk->nvi',G[:,f_],RR[f_],v-RH[f_])+H[:,f_][:,None];T=np.einsum('nij,kj,vk->nvi',G[:,t],RR[t],v-RH[t])+H[:,t][:,None];P=np.where(tt[None,:,None],T,P);z=P[:,:,2];m=np.exp(-(z-z.min(1,keepdims=True))/.0015);m/=m.sum(1,keepdims=True);u=(np.linalg.norm(np.diff(P[:,:,:2],axis=0),axis=-1)*(m[1:]+m[:-1])/2).sum(1)*1000
        lo=c[s][1:]<.004;r=[];i=0
        while i<len(u):
            if lo[i]:
                j=i
                while j<len(u) and lo[j]: j+=1
                r.append(f'[{i}-{j} suma {u[i:j].sum():.0f}mm, medio {u[i+(j-i)//4:max(i+1,j-(j-i)//4)].sum():.1f}, bordes {u[i:i+4].round(1)} {u[max(i,j-4):j].round(1)}]');i=j
            else: i+=1
        print(f.split('work/')[-1],s,' '.join(r))
