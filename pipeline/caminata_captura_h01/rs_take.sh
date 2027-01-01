# retarget of one new take in RS/src: retarget -> arm clearance -> retarget -> knees against the capture
cd /home/claude/work/RS/src;P="/home/claude/bpyenv/bin/python -I";export OMP_NUM_THREADS=1;k=$1
python3 -c "
import json;c=json.load(open('$k.json'));c['arm'].pop('clear',None);json.dump(c,open('/tmp/rs_$k.json','w'))"
$P ../../../scripts/retarget.py /tmp/rs_$k.json /tmp/rs_$k.npz > /tmp/rs_$k.log && $P ../../../scripts/armclear3.py /tmp/rs_$k.npz ${k}_arm.npz 6 > /tmp/rs_${k}_arm.txt && python3 -c "
import json;c=json.load(open('$k.json'));c['arm']['clear']='/home/claude/work/RS/src/${k}_arm.npz';json.dump(c,open('$k.json','w'),indent=1)" && $P ../../../scripts/retarget.py $k.json ${k}_r.npz > $k.log && $P ../../../scripts/polish.py ${k}_r.npz $k.npz > ${k}_pl.txt; tail -4 $k.log; grep rodilla ${k}_pl.txt | cut -c1-140
