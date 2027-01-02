# body GLB + face of human NN: hf_exportar.sh NN body_without_extension out_without_extension check.json   (body = made by deliver5.py from H/NN/base_2k_cara.blend, .glb and .blend)
P="/home/claude/bpyenv/bin/python -I"; S=/home/claude/scripts; export EXD=/home/claude/work/H/$1/ex/
$P $S/ex_export.py $2.glb $3.glb $EXD/clips.json | tail -1 | cut -c1-200; $P $S/hf_check.py $2.glb $3.glb $4 | tail -2 | cut -c1-300; (cd /home/claude/nv; node run.js $3.glb | cut -c1-400)
[ -f $2.blend ] && $P $S/hf_face.py $2.blend $3.blend $EXD/clips.json 2>&1 | grep -E "^OK|Error|line [0-9]"
