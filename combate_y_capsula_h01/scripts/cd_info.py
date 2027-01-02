import sys;sys.path.insert(0,'/home/claude/scripts')
from pk_lib import *
import glob
print(V.shape,tri.shape if 'tri' in globals() else rig['tri'].shape,len(N));print(N)
for b in('Hips','Chest','UpperChest','Neck','Head','LeftShoulder','LeftUpperArm','LeftLowerArm','LeftHand','LeftMiddleProximal','LeftMiddleDistal','LeftThumbMetacarpal' if 'LeftThumbMetacarpal' in I else 'LeftThumbProximal','LeftUpperLeg','LeftLowerLeg','LeftFoot','LeftToes'): print(b,RH[I[b]].round(3))
print('idle pelvis',IH[0,1].round(3),'pies',[IH[0,I[F+'Toes']].round(3) for F in full.values()],'hands',[IH[0,I[F+'Hand']].round(3) for F in full.values()],'sh',IH[0,I['LeftUpperArm']].round(3))
h=SW[:,I['Head']]>.5;print('head y',V[h][:,1].min(),V[h][:,1].max(),'top',V[:,2].max());
for f in sorted(glob.glob(W+'M/cmp/*.npz')):
    d=np.load(f);print(os.path.basename(f)[:-4],len(d['G']),np.round(d['TV'],2) if 'TV' in d else '',end=' | ')
