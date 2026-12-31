import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
reset();m=import_glb(sys.argv[-3]);normalize_height(m,float(sys.argv[-2]));np.save(sys.argv[-1],verts_np(m))
