#!/bin/bash
# Uso: build_human2.sh NN  -> set completo de movimientos sobre un humano ya riggeado (correr antes build_human.sh NN)
set -u
N=$1;S=$(cd "$(dirname "$0")";pwd);PY=${PY:-python};W=${WORK:-$PWD/work}/h$N
LOG=$W/build2.log;: > $LOG
$PY $S/anim_human2.py $W/rig.blend $W/anim2 $W/rig_landmarks.json $N $S/estilos_humanos.json >>$LOG 2>&1 || { echo "FAIL anim $N";exit 1; }
$PY $S/export_glb.py $W/anim2.blend $W/humano_${N}_rig.glb >>$LOG 2>&1 || { echo "FAIL export $N";exit 1; }
NORENDER=1 $PY $S/val_anim.py $W/anim2.blend $W/anim2 $W/rig_landmarks.json >>$LOG 2>&1
ACTS=ALL $PY $S/finger_check.py $W/anim2.blend 2>/dev/null | grep FINGERREP | sed 's/^FINGERREP //' > $W/fingers2.json
$PY $S/val_anim_mesh.py $W/anim2.blend $W/anim2 >>$LOG 2>&1
$PY $S/val_depth.py $W/anim2.blend $W/anim2 >>$LOG 2>&1
python3 $S/check_glb.py $W/humano_${N}_rig.glb > $W/glb_report2.json
echo "DONE $N"
