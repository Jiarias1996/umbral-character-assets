# full.sh cfg : solve arm clearance from zero, then retarget
cd /home/claude/work;P="/home/claude/bpyenv/bin/python -I"; python3 -c "
import json;c=json.load(open('$1.json'));c['arm'].pop('clear',None);json.dump(c,open('/tmp/$1_0.json','w'))"
$P ../scripts/retarget.py /tmp/$1_0.json /tmp/$1_0.npz >/dev/null && $P ../scripts/armclear.py /tmp/$1_0.npz $1_arm.npz 6 $2 && python3 -c "
import json;c=json.load(open('$1.json'));c['arm']['clear']='/home/claude/work/$1_arm.npz';json.dump(c,open('$1.json','w'),indent=1)" && $P ../scripts/retarget.py $1.json $1.npz && $P ../scripts/smoothchk.py $1.npz curves.png > $1_smooth.txt; $P ../scripts/collide.py $1.npz 22 $2 > $1_col.txt; cat $1_smooth.txt | awk '{print $1,$3,$5,$7,"| src",$10,$12,$14}'; cut -c1-120 $1_col.txt
