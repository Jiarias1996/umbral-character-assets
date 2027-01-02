"""MikkTSpace tangents of the face, per corner -> EX/tan.npy (run after ex_shapes.py)"""
import bpy,numpy as np
import sys
H_=f'/home/claude/work/H/{sys.argv[1]}/';W_=H_+'ex/';bpy.ops.wm.open_mainfile(filepath=H_+'base_2k_expr.blend');f=bpy.data.objects['UMBRAL_Face'].data;f.calc_tangents();n=len(f.loops);t=np.empty(n*3,np.float32);s=np.empty(n,np.float32);f.loops.foreach_get('tangent',t);f.loops.foreach_get('bitangent_sign',s);c=np.empty(n*3,np.float32);f.loops.foreach_get('normal',c)
np.save(W_+'tan.npy',np.c_[t.reshape(-1,3),s].reshape(-1,3,4));np.save(W_+'cn.npy',c.reshape(-1,3,3));print('OK tangentes',n,'nulas',int((np.abs(t.reshape(-1,3)).sum(1)<.5).sum()),'normal vs CN',np.abs(c.reshape(-1,3,3)-np.load(W_+'face.npz')['CN']).max())
