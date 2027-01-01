# rebuilds everything of the face from EX/skin.npz, EX/im?.npy and EX/w.npz
set -e; cd /home/claude/scripts; P="/home/claude/bpyenv/bin/python -I"; E=/home/claude/work/EX; export OMP_NUM_THREADS=1
$P ex_build.py | tail -2; $P ex_shapes.py | tail -1 | cut -c1-80; $P ex_clips.py > $E/clips.txt; $P ex_face.py ../work/FC/base_2k_cara.blend $E/base_2k_expr.blend $E/clips.json 2>&1 | grep -E "^OK|Error|line [0-9]"; $P ex_tan.py | tail -1
