# the three GLBs of one human from work/F: exporta.sh NN
n=$1;W=/home/claude/work/F/$n;O=${SAL:-/home/claude/work/F/out};P=/home/claude/bpyenv/bin/python;S=/home/claude/scripts;export OMP_NUM_THREADS=1 EXD=/home/claude/work/H/$n/ex/;mkdir -p $O $W/chk
for k in ${K:-loco:locomocion:cmp pistola:pistola:arm escopeta:escopeta:arm}; do IFS=: read a b d <<< "$k"; G=$O/humano_${n}_$b.glb
if [ $n = 01 ]; then $P $S/v2/h_glb.py $n $a $G | tail -1; else $P $S/v2/h_glb.py $n $a $W/c_$a.glb | tail -1; $P -I $S/ex_export.py $W/c_$a.glb $G $W/clips_cara.json | tail -1 | cut -c1-160; rm $W/c_$a.glb; fi
(cd /home/claude/nv; node run.js $G | tee $W/chk/val_$a.json | cut -c1-200); $P $S/v2/h_glbchk.py $n $G $W/$d - $W/chk/glb_$a.json | cut -c1-420; done
