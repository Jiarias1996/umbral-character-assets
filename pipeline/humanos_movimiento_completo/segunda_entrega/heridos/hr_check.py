"""hr_check.py "NN .." [hands] : exact joins, loops, planted feet, floor, one-frame jumps and (hands) distance of the palm to the clothes"""
import sys,os,json;sys.path.insert(0,'/home/claude/scripts');import bpy
from hr_press import *;import hr_people as PP
from scipy.ndimage import maximum_filter1d as mf
B='/home/claude/work/V2/heridos/';CL=['Injured_Enter','Injured_Idle','Injured_Exit','Injured_Walk','Injured_Walk_Start','Injured_Walk_Stop','Injured_Stumble','Limp_Walk','Limp_Walk_Start','Limp_Walk_Stop','Limp_Run','Limp_Run_Start','Limp_Run_Stop']
J=[('Idle',0,'Injured_Enter',0),('Injured_Enter',-1,'Injured_Idle',0),('Injured_Idle',0,'Injured_Idle',-1),('Injured_Idle',0,'Injured_Exit',0),('Injured_Exit',-1,'Idle',0),('Injured_Idle',0,'Injured_Walk_Start',0),('Injured_Walk_Start',-1,'Injured_Walk',0),('Injured_Walk',0,'Injured_Walk',-1),('Injured_Walk',0,'Injured_Walk_Stop',0),('Injured_Walk_Stop',-1,'Injured_Idle',0),('Injured_Walk',0,'Injured_Stumble',0),('Injured_Stumble',-1,'Injured_Walk',0)]
for k in('Limp_Walk','Limp_Run'): J+=[('Idle',0,k+'_Start',0),(k+'_Start',-1,k,0),(k,0,k,-1),(k,0,k+'_Stop',0),(k+'_Stop',-1,'Idle',0)]
json.dump([dict(de=a,fin_cuadro=b,a=c,cuadro=d) for a,b,c,d in J],open(B+'empalmes.json','w'),indent=1)
if __name__=='__main__':
    R=json.load(open(B+'medidas.json')) if os.path.exists(B+'medidas.json') else {}
    for n in sys.argv[1].split():
        T=target(n);T.path=f'{HW}{n}/rig.npz' if n!='01' else '/home/claude/work/FC/rig.npz';D={};r=R.setdefault(n,{})
        for c in CL+['Idle']:
            f=f'{B}H/{n}/cmp/{c}.npz' if c!='Idle' else (f'/home/claude/work/H/{n}/cmp/Idle.npz' if n!='01' else '/home/claude/work/M/cmp/Idle.npz')
            if os.path.exists(f): d=np.load(f);D[c]=(d['G'].astype(float),d['H'].astype(float))
        jm=(0,0,'');vm=(0,'')
        rel=lambda c,f:(tr(D[c][0][f,0])@D[c][0][f],(D[c][1][f]-D[c][1][f,0])@D[c][0][f,0])
        for a,fa,b,fb in J:
            if a not in D or b not in D: continue
            (g,h),(g2,h2)=rel(a,fa),rel(b,fb);e=np.linalg.norm(h-h2,axis=1).max()*1000;q=np.degrees(Ro.from_matrix(tr(g)@g2).magnitude()).max();jm=max(jm,(round(float(e),3),round(float(q),3),a+'>'+b))
            vv=lambda c,f:(lambda H:(H[f+1]-H[f] if f>=0 else H[f]-H[f-1])*120)(D[c][1]);dv=np.linalg.norm(vv(a,fa if fa==-1 else 0)-vv(b,fb),axis=1);vm=max(vm,(round(float(dv.max()),2),a+'>'+b+':'+T.N[int(dv.argmax())]))
        sl=(0,'');fl=(9,'');ac=[]
        for c in CL:
            if c not in D: continue
            G,H=D[c]
            for k,F in FULL.items():
                cs=T.clear(k,G,H);fl=min(fl,(round(float(cs.min()*1000),1),c+k));v,t=T.sole[k];f_,j_=T.I[F+'Foot'],T.I[F+'Toes'];X=np.where(t[None,:,None],np.einsum('nij,vj->nvi',G[:,j_],(v-T.RH[j_])@T.RR[j_])+H[:,j_][:,None],np.einsum('nij,vj->nvi',G[:,f_],(v-T.RH[f_])@T.RR[f_])+H[:,f_][:,None])
                # how far the piece of sole that is on the floor moves, added over the whole stance
                z=X[:,:,2];w=np.exp(-np.maximum((z[1:]+z[:-1])/2,0)/.0015)+1e-12;dd=((X[1:]-X[:-1])[:,:,:2]*w[:,:,None]).sum(1)/w.sum(1)[:,None];on=(cs[1:]<.003)&(cs[:-1]<.003)&(np.linalg.norm(dd,axis=1)*120<.3);i=0
                while i<len(on):
                    if on[i]:
                        j=i
                        while j<len(on) and on[j]: j+=1
                        if j-i>10: u_=np.cumsum(dd[i:j],0);sl=max(sl,(round(float(np.linalg.norm(u_-np.median(u_,0),axis=1).max()*1000),1),f'{c}{k}@{i}-{j}'))
                        i=j
                    else: i+=1
            K=H-H[:,1:2];y=np.linalg.norm(np.diff(K,2,axis=0),axis=2)*14400
            for b in('LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot','Head','UpperChest'):
                z=y[:,T.I[b]];m=mf(np.r_[z[3:],0,0,0],3)*0+np.median(z);loc=np.array([np.r_[z[max(0,i-9):max(0,i-2)],z[i+3:i+10]].max() if len(z)>12 else 0 for i in range(len(z))]);e=z-2.2*loc-25;i=int(e.argmax())
                if e[i]>0: ac.append((round(float(z[i])),f'{c}.{b}@{i}'))
        r.update(empalme_mm_grados=jm,salto_vel=vm,resbala_mm=sl,piso_mm=fl,tirones=sorted(ac,reverse=True)[:4]);print(n,'empalme',jm,'| vel',vm,'| resbala',sl,'| piso',fl,'| tirones',sorted(ac,reverse=True)[:3],flush=True)
        if len(sys.argv)>2:
            P=Press(T);o={}
            for k,sp in PP.P[n]['press'].items():
                X=[];Y=[]
                for c in('Injured_Idle','Injured_Walk','Injured_Walk_Start','Injured_Walk_Stop'):
                    G,H=D[c]
                    for f in np.linspace(0,len(G)-1,7).astype(int):
                        pp=P.skin(G[f],H[f]);ex={k}|({x for x in PP.P[n]['press'] if x!=k and list(PP.P[n]['press']).index(x)>list(PP.P[n]['press']).index(k)});t,_=P.tree(pp,ex);X.append(np.percentile(P.sd(t,pp[P.pv[k]]),[3,25,50])*1000);Y.append([-np.percentile(P.sd(t,pp[P.handv[k]]),2)*1000,-np.percentile(P.sd(t,pp[P.forev[k]]),2)*1000])
                X,Y=np.array(X),np.array(Y);o[k]=dict(palma_p3_p25_p50=np.median(X,0).round(1).tolist(),peor_p25=round(float(X[:,1].max()),1),mano_dentro_max=round(float(Y[:,0].max()),1),antebrazo_dentro_max=round(float(Y[:,1].max()),1))
            r['manos']=o;print('   manos',o,flush=True)
    json.dump(R,open(B+'medidas.json','w'),indent=1,ensure_ascii=False)
