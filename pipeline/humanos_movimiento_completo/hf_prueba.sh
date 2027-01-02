# face of one human put on a test body, with every check: hf_prueba.sh NN   (leaves H/NN/fx/prueba_cara.glb and cara_check.json)
cd /home/claude/scripts; P="/home/claude/bpyenv/bin/python -I"; N=$1; H=/home/claude/work/H/$N; export OMP_NUM_THREADS=1 EXD=$H/ex/
$P hf_prueba.py $N $H/fx/prueba 2>&1 | grep -E "^ERROR [A-CE-Z]|Traceback|Error:"
$P ex_export.py $H/fx/prueba.glb $H/fx/prueba_cara.glb $EXD/clips.json 2>&1 | tail -2 | cut -c1-300
$P hf_check.py $H/fx/prueba.glb $H/fx/prueba_cara.glb $H/fx/cara_check.json 2>&1 | tail -40
(cd /home/claude/nv; node run.js $H/fx/prueba_cara.glb | cut -c1-900)
