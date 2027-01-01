"""frame-by-frame comparison of the captured skeleton and the UMBRAL skeleton: csv + summary + figure"""
import sys,json,csv;sys.path.insert(0,'/home/claude/scripts')
from src import *;from PIL import Image,ImageDraw,ImageFont
d=np.load(sys.argv[1]);N=[str(x) for x in d['names']];H=d['H'];n=len(H)-1;out=sys.argv[2]
M={'ua':'UpperArm','fa':'LowerArm','hand':'Hand','th':'UpperLeg','sh':'LowerLeg','ft':'Foot','toe':'Toes'};F={'L':'Left','R':'Right'}
def jt(src):
    J={}
    for s in'LR':
        for k,v in M.items(): J[s+k]=d['ref_'+s+k] if src else H[:,N.index(F[s]+v)]
    return J
def curves(J):
    c={};fw=np.array([0,-1,0.]);sag=lambda v:np.degrees(np.arctan2(v@fw,-v[:,2]))
    p=J['Lth']-J['Rth'];c['pelvis rotación']=np.degrees(np.arctan2(-p[:,1],p[:,0]));c['pelvis oblicuidad']=np.degrees(np.arcsin(p[:,2]/np.linalg.norm(p,axis=1)));q=J['Lua']-J['Rua'];c['tórax rotación']=np.degrees(np.arctan2(-q[:,1],q[:,0]))
    for s in'LR':
        e={'L':'izq','R':'der'}[s];sg=1 if s=='L' else -1;t=J[s+'sh']-J[s+'th'];u=J[s+'fa']-J[s+'ua'];f=J[s+'hand']-J[s+'fa']
        c['cadera '+e]=sag(t);c['rodilla '+e]=ang(t,J[s+'ft']-J[s+'sh']);b=J[s+'toe']-J[s+'ft'];c['pie '+e]=np.degrees(np.arcsin(b[:,2]/np.linalg.norm(b,axis=1)));c['pie '+e]-=np.median(c['pie '+e])
        c['hombro '+e]=sag(u);c['separación brazo '+e]=np.degrees(np.arctan2(sg*u[:,0],-u[:,2]));c['codo '+e]=ang(u,f)
    return {k:v[:n] for k,v in c.items()}
A,B=curves(jt(1)),curves(jt(0))
with open(out+'/comparacion_cuadro_a_cuadro.csv','w') as fh:
    w=csv.writer(fh);w.writerow(['cuadro_120hz','tiempo_s']+[f'{k} {x}' for k in A for x in('captura','umbral')])
    for i in range(n): w.writerow([i,round(i/120,4)]+[round(float(x[k][i]),2) for k in A for x in(A,B)])
S={}
for k in A:
    e=B[k]-A[k];S[k]=dict(rango_captura=[round(float(A[k].min()),1),round(float(A[k].max()),1)],rango_umbral=[round(float(B[k].min()),1),round(float(B[k].max()),1)],diferencia_media=round(float(np.abs(e).mean()),1),diferencia_max=round(float(np.abs(e).max()),1),cuadro_max=int(np.abs(e).argmax()),correlacion=round(float(np.corrcoef(A[k],B[k])[0,1]),3));print(k,S[k])
json.dump(S,open(out+'/comparacion_resumen.json','w'),indent=1,ensure_ascii=False)
ft=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',z);ks=['pelvis rotación','tórax rotación','pelvis oblicuidad']+[a+' '+b for a in('cadera','rodilla','pie','hombro','codo') for b in('izq','der')];W,Hh=620,190
im=Image.new('RGB',(W*3+20,Hh*5+70),'white');D=ImageDraw.Draw(im);D.text((20,16),sys.argv[3] if len(sys.argv)>3 else 'Ángulos por cuadro en dos zancadas (grados)',fill=(20,20,20),font=ft(24));D.line([(W*2-10,32),(W*2+40,32)],fill=(120,125,130),width=4);D.text((W*2+50,20),'captura real',fill=(60,60,60),font=ft(18));D.line([(W*2+230,32),(W*2+280,32)],fill=(208,80,20),width=4);D.text((W*2+290,20),'UMBRAL',fill=(60,60,60),font=ft(18))
for i,k in enumerate(ks):
    x0=20+(i%3)*W;y0=70+(i//3)*Hh;lo=min(A[k].min(),B[k].min());hi=max(A[k].max(),B[k].max());pad=(hi-lo)*.08;lo-=pad;hi+=pad;Y=lambda v:y0+Hh-20-(v-lo)/(hi-lo)*(Hh-52)
    D.text((x0,y0+2),k[0].upper()+k[1:],fill=(20,20,20),font=ft(16))
    for v in(round(float(min(A[k].min(),B[k].min()))),round(float(max(A[k].max(),B[k].max())))): D.line([(x0+40,Y(v)),(x0+W-30,Y(v))],fill=(225,228,230));D.text((x0,Y(v)-9),str(v),fill=(110,110,110),font=ft(13))
    for c,col in((A,(120,125,130)),(B,(208,80,20))): D.line([(x0+40+j*(W-70)/(n-1),Y(v)) for j,v in enumerate(c[k])],fill=col,width=3)
im.save(out+'/comparacion_curvas.png')
