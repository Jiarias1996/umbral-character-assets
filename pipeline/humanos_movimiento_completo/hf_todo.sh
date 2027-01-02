# the whole face of one human from cara.json: hf_todo.sh NN
cd /home/claude/scripts; P="/home/claude/bpyenv/bin/python -I"; N=$1; H=/home/claude/work/H/$N; export OMP_NUM_THREADS=1 EXD=$H/ex/; L=$H/fx/log.txt; : > $L
f(){ "$@" >> $L 2>&1 || { echo "FALLA $N: $*"; tail -4 $L; exit 1; }; }
f $P hf_build.py $N; f $P hf_shapes.py $N; f $P hf_clips.py $N; f $P hf_face.py $H/base_2k_cara.blend $H/base_2k_expr.blend $H/ex/clips.json; f $P hf_tan.py $N
grep -E "^T0|pliegue|lazos|piel|borde|quitados|costura|boca|iris|ceja|formas .* vert|^OK|sin resolver" $L
