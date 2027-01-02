# rig of one human from its original mesh, same steps that made humano 01, with the hip joint at its anatomical height under the clothes: h_build.sh NN
N=$1;R=/home/claude/umbral-character-assets;PY="/home/claude/bpyenv/bin/python";W=/home/claude/work/H/$N;mkdir -p $W/fx;cd $W;export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1;S=/home/claude/scripts
case $N in 02) Z=.85;;03) Z=.855;;04) Z=.85;;05) Z=.845;;06) Z=.84; export NECKZ=1.525;;07) Z=.877; export CUT_LEGS=1;;08) Z=.885;;09) Z=.845;;10) Z=.86; export CUT_LEGS=1 CROTCH_FIX=0.765;;11) Z=.85;;12) Z=.85;;13) Z=.855; export CUT_LEGS=1 CROTCH_FIX=0.76;;14) Z=.89;;esac
export HIPZ=$Z
f(){ "$@" >> $W/rig.log 2>&1 || { echo "FALLA $N: $*"; tail -4 $W/rig.log; exit 1; }; }; :> $W/rig.log
f $PY $S/pipe/rig_human.py $R/humanos/$N.glb $W/rig; f $PY $S/pipe/add_helpers.py $W/rig.blend $W/rig_h.blend; f $PY $S/h_base.py $N; f $PY -I $S/hf_weights.py $N; $PY $S/h_rig2.py $N 2>&1 | grep -E "malla|caderas|Error"
