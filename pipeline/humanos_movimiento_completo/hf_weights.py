"""face and skull rigid, the bending in the neck, collars follow the neck and the chest but never the chin: base_2k.blend -> base_2k_cara.blend (only vertex weights change).  hf_weights.py NN"""
import bpy,sys,json,numpy as np
n=sys.argv[-1];W_=f'/home/claude/work/H/{n}/'
# top edge of collar / scarf seen from the side (y,z in mm), gap between the collar and the rigid skull in front, under the jaw, at the nape
CL={'02':('-50,1418 20,1455 100,1485',(8,20,18)),'03':('-50,1432 -30,1445 20,1460 100,1480',(8,20,6)),'04':('-50,1425 20,1470 96,1524 120,1524',(8,20,18)),'05':('-50,1425 20,1490 76,1530 110,1530',(8,18,14)),'06':('-122,1456 -95,1456 -70,1447 -40,1455 20,1495 85,1535 110,1535',(5,18,14)),'07':('-60,1445 -27,1465 20,1480 84,1500 110,1500',(8,18,16)),'08':('-60,1415 -20,1432 20,1450 114,1492',(8,20,18)),'09':('-60,1415 -38,1428 20,1455 104,1482',(8,20,16)),'10':('-55,1440 20,1468 98,1496',(8,18,14)),'11':('-60,1405 -40,1415 20,1462 90,1480',(8,20,14)),'12':('-76,1450 20,1505 91,1531 110,1531',(8,14,12)),'13':('-60,1428 -40,1440 20,1475 100,1509',(8,18,16)),'14':('-60,1412 -30,1425 20,1445 69,1475 100,1478 108,1440',(8,20,16))}
U01=([-30.,9.,55.,87.],[1469.,1497.,1511.,1512.])
bpy.ops.wm.open_mainfile(filepath=W_+'base_2k.blend');ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];m=me.data;N=len(m.vertices)
v=np.empty(N*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)*1000;x,y,z=v.T;gn=[g.name for g in me.vertex_groups];W=np.zeros((N,len(gn)))
for q in m.vertices:
    for g in q.groups: W[q.index,g.group]=g.weight
c=json.load(open(W_+'cara.json'));pts,gap=CL[n];p=np.array([[float(a) for a in q.split(',')] for q in pts.split()]);cl=np.interp(y,p[:,0],p[:,1]);dz=c['chin']-1485
ya=np.array([-45.,-30.,9.,55.,87.]);ca=np.interp(ya,p[:,0],p[:,1]);ua=np.r_[ca[0]+gap[0],np.maximum(np.interp(ya[1:],*U01)+dz,ca[1:]+np.array([gap[1],gap[1],gap[2],gap[2]]))]
if n in('03','14'): ua[3:]=ca[3:]+gap[2]
U=np.interp(y,ya,ua-ca)+cl;U=np.maximum(U,cl+4);L=cl-6;ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
hd,nk,uc=(gn.index(k) for k in('Head','Neck','UpperChest'));h=ss((z-L)/(U-L));q=.25+.45*ss((z-cl+55)/55);k=ss((z-cl+14)/14);a=W[:,hd]+W[:,nk]
up=np.zeros_like(W);up[:,hd]=h;up[:,nk]=(1-h)*q;up[:,uc]=(1-h)*(1-q)
lo=W.copy();t=W[:,hd]+.4*W[:,nk];lo[:,hd]=0;lo[:,nk]=.6*W[:,nk];lo[:,uc]+=t
zone=(a>.02)|((z>cl)&(np.abs(x)<150));K=(k*zone)[:,None];NW=up*K+lo*(1-K)*zone[:,None]+W*(~zone)[:,None]
s=np.sort(NW,1)[:,-4][:,None];NW=np.where(NW<s,0,NW);NW[NW<1e-3]=0;NW/=NW.sum(1,keepdims=True);assert (NW>0).sum(1).max()<=4
ch=np.where(np.abs(NW-W).max(1)>1e-5)[0]
for j,g in enumerate(gn):
    on=ch[NW[ch,j]>0];off=ch[(NW[ch,j]==0)&(W[ch,j]>0)]
    if len(off): me.vertex_groups[j].remove(off.tolist())
    for i in on: me.vertex_groups[j].add([int(i)],float(NW[i,j]),'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=W_+'base_2k_cara.blend',compress=True,copy=True)
r=dict(np.load(W_+'fx/raw.npz'));r['W']=NW.astype(np.float32);r['wn']=np.array(gn);np.savez(W_+'fx/raw.npz',**r);print('PESOS',n,'cambian',len(ch),'rigidos',int((NW[:,hd]>.9999).sum()),'U-cl',(ua-ca).round())
