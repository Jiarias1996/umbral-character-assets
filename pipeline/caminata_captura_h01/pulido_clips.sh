cd /home/claude/work;P="/home/claude/bpyenv/bin/python"; export PYTHONPATH= W_=/home/claude/work/P/
$P ../scripts/finish.py cyc:P/c0702.npz cyc:P/r0907.npz cyc:P/sl.npz cyc:P/sr.npz cyc:P/k136.npz
echo cyc:P/c0702.npz cyc:P/r0907.npz cyc:P/sl.npz cyc:P/sr.npz cyc:P/k136.npz | xargs -P 4 -n 1 $P ../scripts/spread.py
ac(){ $P ../scripts/armclear4.py $1 /tmp/ac_$(basename $1) 3 rig.npz $3 > /tmp/ac_$(basename $1 .npz).txt && $P ../scripts/armpost2.py $1 /tmp/ac_$(basename $1) $2; }; export -f ac; export P
echo "P/r0907.npz cyc 5 P/sl.npz cyc 8 P/sr.npz cyc 8 P/k136.npz cyc 8 P/id.npz const 60" | xargs -P 4 -n 3 bash -c 'ac $0 $1 $2' 
ac P/c0702.npz cyc 6; ac P/c0702.npz cyc 4; ac P/r0907.npz cyc 3
$P ../scripts/compose.py P/cmp && (TR= ; unset TR; $P ../scripts/trans.py P/cmp & $P ../scripts/turns.py P/cmp & $P ../scripts/turns180.py P/cmp & wait)
ls P/cmp/*.npz | grep -vE "/(Idle|Walk|Run|Stealth|Strafe_Left|Strafe_Right).npz" | xargs -P 4 -n 4 $P ../scripts/finish.py
ls P/cmp/*.npz | grep -vE "/(Idle|Walk|Run|Stealth|Strafe_Left|Strafe_Right|Walk_Turn_Left_90).npz" | xargs -P 4 -n 1 $P ../scripts/spread.py; SP=24 $P ../scripts/spread.py P/cmp/Walk_Turn_Left_90.npz
ls P/cmp/*.npz | grep -vE "/(Idle|Walk|Run|Stealth|Strafe_Left|Strafe_Right).npz" | xargs -P 4 -n 1 bash -c 'ac $0 open 8; ac $0 open 6' 
for a in c0702:Walk r0907:Run sl:Strafe_Left sr:Strafe_Right k136:Stealth; do cp P/${a%:*}.npz P/cmp/${a#*:}.npz; done
