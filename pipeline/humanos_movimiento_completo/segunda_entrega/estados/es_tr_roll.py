"""same loop, another first frame.  tr_roll.py in.npz out.npz frame"""
import sys,numpy as np
d=dict(np.load(sys.argv[1]));k=int(sys.argv[3]);G,H=d['G'],d['H'];n=len(G)-1;TV=np.array(d['TV'],float) if 'TV' in d else np.array([0,-float(d['travel']),0]);i=(np.arange(n+1)+k);q=i//n;j=i%n;root=TV*k/n
d['G']=G[j];H2=H[j]+q[:,None,None]*TV-root;H2[:,0]=TV*np.arange(n+1)[:,None]/n;o={x:d[x] for x in('names','fps','travel','ev') if x in d};o.update({x:np.asarray(d[x])[j] for x in d if x.startswith('mano_') and np.ndim(d[x])});np.savez(sys.argv[2],G=d['G'],H=H2,TV=TV,rodado=k,**o)
