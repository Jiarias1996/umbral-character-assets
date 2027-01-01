# one.sh cfg : retarget -> arm clearance -> retarget -> checks -> bake (120 Hz)
cd /home/claude/work;P="/home/claude/bpyenv/bin/python -I";k=$1
python3 -c "
import json;c=json.load(open('$k.json'));c['arm'].pop('clear',None);json.dump(c,open('/tmp/$k"_0".json','w'))"
$P ../scripts/retarget.py /tmp/${k}_0.json /tmp/${k}_0.npz >/dev/null && $P ../scripts/armclear3.py /tmp/${k}_0.npz ${k}_arm.npz 6 > ${k}_arm.txt && python3 -c "
import json;c=json.load(open('$k.json'));c['arm']['clear']='/home/claude/work/${k}_arm.npz';json.dump(c,open('$k.json','w'),indent=1)" && $P ../scripts/retarget.py $k.json $k.npz > $k.log
$P ../scripts/smoothchk.py $k.npz ${k}_curves.png > ${k}_smooth.txt & $P ../scripts/collide.py $k.npz 18 > ${k}_col.txt & $P ../scripts/ground.py $k.npz > ${k}_pies.json & $P ../scripts/bake.py base_2k.blend $k.npz MC_Walk 1 ${k}_120.blend > ${k}_bake.txt 2>&1 & wait
