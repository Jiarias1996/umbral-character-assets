"""curves of a blow, ours and its capture: p2_medir.py dir_cmp dir_ref out.json clip..."""
import sys;sys.path.insert(0,'/home/claude/scripts')
import numpy as np,json,os
from scipy.ndimage import gaussian_filter1d as gf
full={'L':'Left','R':'Right'}
def yaw(a,b): d=a-b;return np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,0])))
def one(get,hits,n):
    """get(k): joint path"""
    o=[];hy=yaw(get('Lth'),get('Rth'));sy=yaw(get('Lua'),get('Rua'));R_={}
    for s,part,f in hits:
        if part=='guardia': continue
        k=s+('hand' if part=='puño' else 'sh' if part=='rodilla' else 'toe');p=get(k);ref=get('Hroot') ;v=np.linalg.norm(np.gradient(p,axis=0),axis=1)*120;dh=np.gradient(gf(hy,1.5))*120;ds=np.gradient(gf(sy,1.5))*120;a=max(0,f-26);q=slice(a,f+3);hp=get('hips');vh=np.linalg.norm(np.gradient(gf(hp,1.5,axis=0),axis=0)[:,:2],axis=1)*120
        pk=lambda x:int(a+np.argmax(np.abs(x[q])))-f
        u=get(s+'fa')-get(s+'ua');w=get(s+'hand')-get(s+'fa');el=180-np.degrees(np.arccos(np.clip((u[f]@w[f])/np.linalg.norm(u[f])/np.linalg.norm(w[f]),-1,1)))
        base=(get('Lft')[0]+get('Rft')[0])/2
        o.append(dict(golpe=part+' '+s,f=f,v_max=round(float(v[q].max()),1),v_contacto=round(float(v[f]),1),v_pico_cuadro=pk(v),cadera_gira=round(float(np.ptp(hy[q])),0),cadera_pico=pk(dh),hombros_giran=round(float(np.ptp(sy[q])),0),hombros_pico=pk(ds),cadera_avanza_cm=round(float(np.linalg.norm((hp[f]-hp[a])[:2])*100),1),codo=round(float(el)),alcance=round(float(-(p[f]-base)[1]),2),alto=round(float(p[f,2]),2)))
    for s in'LR':
        t=get(s+'toe');a=get(s+'ft');y=np.degrees(np.unwrap(np.arctan2((t-a)[:,0],-(t-a)[:,1])));R_[s]=dict(pie_giro=[round(float((y-y[0]).min())),round(float((y-y[0]).max()))],talon_sube_cm=round(float((a[:,2]-a[0,2]).max()*100),1),punta_viaja_cm=round(float(np.linalg.norm((t-t[0])[:,:2],axis=1).max()*100),1))
    return o,R_
def our(f):
    z=np.load(f);H=z['H'].astype(float);I={str(b):i for i,b in enumerate(z['names'])};m=dict(ua='UpperArm',fa='LowerArm',hand='Hand',th='UpperLeg',sh='LowerLeg',ft='Foot',toe='Toes')
    def g(k):
        if k=='hips': return H[:,I['Hips']]
        if k=='Hroot': return H[:,0]
        return H[:,I[full[k[0]]+m[k[1:]]]]
    return g,H,json.loads(str(z['hits'])) if 'hits' in z.files else []
def refg(f):
    z=np.load(f);return lambda k:z['ref_hips' if k=='Hroot' else 'ref_'+k].astype(float)
if __name__=='__main__':
    cd,rd,out,*cl=sys.argv[1:];O={}
    for k in cl:
        g,H,hits=our(f'{cd}/{k}.npz');o,r=one(g,hits,len(H));O[k]=dict(golpes=o,pies=r);print('##',k,len(H)-1);[print('  ',json.dumps(x,ensure_ascii=False)) for x in o];print('   pies',json.dumps(r))
        if os.path.exists(f'{rd}/{k}.npz'):
            o,r=one(refg(f'{rd}/{k}.npz'),hits,0);O[k]['captura']=dict(golpes=o,pies=r);[print('  A',json.dumps(x,ensure_ascii=False)) for x in o];print('  A pies',json.dumps(r))
    json.dump(O,open(out,'w'),indent=1,ensure_ascii=False)
