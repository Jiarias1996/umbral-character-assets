#!/bin/bash
# es_hoja.sh out K take...  whole takes, two columns
export OMP_NUM_THREADS=1;P=/home/claude/bpyenv/bin/python;o=$1;K=$2;shift 2;L=();R=();i=0
for t in "$@";do case $t in *:*) j=$t:$K;; *) j=$t:0:0:$K;;esac;if [ $((i%2)) = 0 ];then L+=($j);else R+=($j);fi;i=$((i+1));done
$P es_stick.py $o.a.png "${L[@]}";$P es_stick.py $o.b.png "${R[@]}"
$P -c "
from PIL import Image
a=Image.open('$o.a.png');b=Image.open('$o.b.png');c=Image.new('RGB',(a.width+b.width+6,max(a.height,b.height)),(120,120,0));c.paste(a,(0,0));c.paste(b,(a.width+6,0));c.save('$o')"
rm -f $o.a.png $o.b.png
