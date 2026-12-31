# Scripts de la mejora de movimiento (fases 1 y 2)

Corren con Blender 5.3 sin interfaz (paquete `bpy` de PyPI, Python 3.13) y usan los módulos de `pipeline/` de la fase anterior (`common.py`, `posing.py`, `hand_tune.py`, `anim_human2.py`, etc.).

| Script | Qué hace |
|---|---|
| `audit_motion.py blend out.json human/robot` | métricas cuadro a cuadro de cada clip (velocidad y aceleración angular, saltos, cierre de bucle, pelvis, tronco, cabeza, simetría) |
| `audit_summary.py` | resume las auditorías de los 19 |
| `audit_deform.py rig.blend out.json` | prueba de estrés de muñeca, codo, rodilla, hombro y cadera |
| `val_ground.py blend` | punto más bajo de la malla deformada por clip |
| `add_helpers.py rig.blend out.blend` | agrega hueso de giro del antebrazo y huesos de volumen de codo y rodilla |
| `helpers_drive.py` | calcula el ángulo de esos huesos en cada cuadro |
| `anim_human3.py rig_h.blend out landmarks.json NN estilos.json` | marcha nueva, arranque, frenada, giros e idle; rehace el resto de los clips con los huesos de apoyo |
| `anim_boss03.py rig.blend out landmarks.json` | los 13 clips del jefe |
| `compare_render.py`, `sbs_video.py`, `solo_video.py` | renders con Cycles y videos antes/después |
