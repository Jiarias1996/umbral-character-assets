"""faces of the capsule: sadness, anguish, crying, resignation, anxiety, sustained scream. Same machinery as ex_clips.py (shape weights and eye turn, hand made, no capture). Writes EXC/clips.json with everything that was there plus these."""
src=open('/home/claude/scripts/ex_clips.py').read().replace("W_='/home/claude/work/EX/'","W_='/home/claude/work/EXC/'")
i=src.index("if __name__=='__main__':");exec(src[:i])
D13=lambda d:{k:v/1.3 if k.startswith(('Brow_Down','Squint','Cheek_Raise','Nose_Sneer','Mouth_Stretch')) else v for k,v in d.items()}
NEW={
 # depressed: inner brows up, heavy lids, corners down, nothing tense
 'Sad':{'Brow_InnerUp':.85,**LR('Brow_Down',.18,.22),**LR('Blink',.20,.24),**LR('Mouth_Frown',.62,.55),'Lids_Down':.20,'Chin_Raise':.22,'Lips_Part':.06,**LR('Cheek_Raise',.05)},
 # empty: the face has given up, lids half down, mouth a little open
 'Resigned':{'Brow_InnerUp':.34,**LR('Blink',.30,.34),**LR('Mouth_Frown',.30,.24),'Lips_Part':.16,'Jaw_Open':.045,'Lids_Down':.15},
 # anguish: brows knotted and up, lips pulled and pressed, short breath
 'Anguish':{'Brow_InnerUp':1.0,**LR('Brow_Down',.70,.80),**LR('Squint',.42,.50),**LR('Cheek_Raise',.38,.45),**LR('Mouth_Frown',.70,.62),**LR('Mouth_Stretch',.55,.45),'Lips_Part':.18,'Jaw_Open':.07,'Chin_Raise':.45,'Nostril_Flare':.5,'Lower_Lip_Down':.12},
 # crying: eyes squeezed, mouth stretched square, chin trembling
 'Cry':{'Brow_InnerUp':1.0,**LR('Brow_Down',.85,.95),**LR('Squint',.95,1.05),**LR('Blink',.42,.46),**LR('Cheek_Raise',.90,1.0),**LR('Nose_Sneer',.35,.45),**LR('Mouth_Stretch',.85,1.0),**LR('Mouth_Frown',.75,.65),'Upper_Lip_Raise':.35,'Lower_Lip_Down':.40,'Jaw_Open':.17,'Lips_Part':.2,'Chin_Raise':.55,'Nostril_Flare':.55},
 # anxious: eyes that do not rest, brow uneven, lips pressed
 'Anxious':{'Brow_InnerUp':.55,**LR('Brow_Down',.42,.30),**LR('Brow_OuterUp',.05,.14),**LR('Eye_Wide',.28,.34),'Lips_Press':.40,**LR('Mouth_Stretch',.18,.30),**LR('Mouth_Frown',.22,.30),'Chin_Raise':.20,'Nostril_Flare':.35},
 # screaming for help, held
 'Despair':{'Brow_InnerUp':1.0,**LR('Brow_Down',.70,.78),**LR('Eye_Wide',.35,.28),**LR('Squint',.25,.32),**LR('Cheek_Raise',.60,.66),**LR('Nose_Sneer',.30,.38),'Jaw_Open':.74,**LR('Mouth_Stretch',.80,.72),**LR('Mouth_Frown',.35,.30),'Upper_Lip_Raise':.45,'Lower_Lip_Down':.55,'Nostril_Flare':.8}}
POSE.update({k:D13(v) for k,v in NEW.items()})
fam('Sad',11.,.90,1.40,1.3,'tristeza, depresión: cejas juntas hacia arriba, párpados pesados, comisuras caídas, mirada al piso',bl=[(2.1,.14,.06,.32),(6.9,.14,.08,.34)],gz=[(1.1,-4,11),(3.6,3,13),(5.9,-2,9),(8.4,-7,12),(10.1,0,10)],br=(3,.01,.05,.12),quiver=.10,sd=110,life=.035)
fam('Resigned',13.,1.20,1.40,1.5,'resignación vacía: cara floja, mirada perdida, parpadeos lentos',bl=[(3.2,.18,.10,.40),(9.0,.18,.14,.42)],gz=[(2.6,2,7),(7.7,-2,8),(11.6,0,7)],br=(3,.02,.06,.08),sd=120,life=.02)
fam('Anguish',7.,.50,1.10,1,'angustia: frunce y levanta las cejas, aprieta la boca, le tiembla el mentón',bl=[(1.4,.10,.10,.26),(4.9,.11,.22,.28)],gz=[(.7,-5,6),(2.3,6,3),(3.7,2,8),(5.3,-6,5),(6.4,0,5)],br=(4,.06,.14,.40),quiver=.40,sd=130,life=.06)
fam('Cry',6.,.60,1.30,1,'llanto: ojos apretados, boca estirada, el aire entra cortado',bl=[(.7,.12,.90,.30),(3.1,.12,1.25,.34)],gz=[(.6,2,10),(3.0,-3,12),(5.2,0,10)],br=(7,.13,.16,.50),quiver=.55,sd=140,life=.08)
fam('Anxious',8.,.45,.90,.9,'ansiedad: la mirada no descansa, aprieta los labios, parpadea de más',bl=[.9,(2.7,.08,.02,.15),2.98,5.1,(7.0,.08,.03,.16)],gz=[(.5,-12,2),(1.1,-15,0),(1.9,8,3),(2.75,13,0),(3.6,4,6),(4.5,-7,8),(5.15,10,-2),(6.1,15,1),(6.8,-3,3),(7.4,0,1)],br=(5,.01,.10,.45),sd=150,life=.06)
fam('Despair',5.,.22,.70,.5,'grito sostenido pidiendo ayuda, con cortes para tomar aire',bl=[(1.9,.09,.18,.24)],gz=[(.8,-4,-1),(2.0,5,0),(3.4,1,2),(4.4,0,0)],br=(2,.26,.05,.30),quiver=.10,sd=160,life=.07)
# eyes closed, to add on top
t=T(1.);raw('Eyes_Closed',t,bl2(np.ones(len(t))*1.),'párpados cerrados, pose para mezclar',True)
if __name__=='__main__':
    json.dump(dict(fps=FPS,formas=NM,clips=OUT),open(W_+'clips.json','w'),separators=(',',':'))
    old=json.load(open('/home/claude/work/M/ex/clips.json'))['clips'];print('iguales los de antes:',all(old[k]==json.loads(json.dumps(OUT[k])) for k in old),len(old),'->',len(OUT))
