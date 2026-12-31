#!/bin/bash
# Uso: build_human.sh NN   -> rig + manos + animaciones + GLB + reportes para humanos/NN.glb
set -u
N=$1;S=$(cd "$(dirname "$0")";pwd);REPO=$(cd "$S/../..";pwd);PY=${PY:-python};W=${WORK:-$PWD/work}/h$N
mkdir -p $W;LOG=$W/build.log;: > $LOG
$PY $S/rig_human.py $REPO/humanos/$N.glb $W/rig >>$LOG 2>&1 || { echo "FAIL rig $N";exit 1; }
$PY $S/hand_tune.py $W/rig.blend >>$LOG 2>&1 || { echo "FAIL manos $N";exit 1; }
$PY $S/anim_human.py $W/rig.blend $W/anim $W/rig_landmarks.json >>$LOG 2>&1 || { echo "FAIL anim $N";exit 1; }
$PY $S/export_glb.py $W/anim.blend $W/humano_${N}_rig.glb >>$LOG 2>&1 || { echo "FAIL export $N";exit 1; }
NORENDER=1 $PY $S/validate.py $W/rig.blend $W/poses >>$LOG 2>&1
NORENDER=1 $PY $S/val_anim.py $W/anim.blend $W/anim $W/rig_landmarks.json >>$LOG 2>&1
$PY $S/val_anim_mesh.py $W/anim.blend $W/anim >>$LOG 2>&1
$PY $S/finger_check.py $W/anim.blend 2>/dev/null | grep FINGERREP | sed 's/^FINGERREP //' > $W/fingers_report.json
python3 $S/check_glb.py $W/humano_${N}_rig.glb > $W/glb_report.json
grep -E "^FINGERS|^HANDTUNE|^HANDAMTS" $LOG > $W/hands.txt
echo "DONE $N"
