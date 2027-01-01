import bpy
bpy.ops.wm.open_mainfile(filepath='/home/claude/umbral-character-assets/reconstruccion_h01/blender/humano_01_rig_corregido_y_carrera.blend')
for i in bpy.data.images:
    if i.size[0]>2048: i.scale(2048,2048);i.pack()
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/base_2k.blend')
