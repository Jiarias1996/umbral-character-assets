#!/bin/bash
# retarget of a walking take of TR/src and the usual passes: knees against the capture, last pass, legs apart.  tr_take.sh name cyc|open
cd /home/claude/work/TR/src;export OMP_NUM_THREADS=1;P="/home/claude/bpyenv/bin/python -I";S=/home/claude/scripts;k=$1;c=$([ $2 = cyc ] && echo cyc:)
$P $S/bk_retarget.py $k.json ${k}_r.npz > $k.log 2>&1 || { tail -5 $k.log; exit 1; }
[ $2 = cyc ] && $P $S/polish.py ${k}_r.npz ${k}_p.npz '{"cyc":1}' > ${k}_pl.txt 2>&1 || cp ${k}_r.npz ${k}_p.npz
cp ${k}_p.npz $k.npz;[ $2 = cyc ] && { $P $S/finish.py cyc:$k.npz; $P $S/rs_spread.py cyc:$k.npz; } >> ${k}_pl.txt 2>&1;echo "== $k";tail -3 $k.log | cut -c1-300;grep -v "^$" ${k}_pl.txt | tail -6 | cut -c1-260
