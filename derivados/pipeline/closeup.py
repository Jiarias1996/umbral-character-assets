import sys,json;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import POSES
args=json.loads(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=args['blend'])
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for shot in args['shots']:
    POSES[shot['pose']](ob);bpy.context.view_layer.update()
    shoot(tuple(shot['c']),shot['size'],shot['ang'],shot['out'],elev_deg=shot.get('elev',0),res=360)
