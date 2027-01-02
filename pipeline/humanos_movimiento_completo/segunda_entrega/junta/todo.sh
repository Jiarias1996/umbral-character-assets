seq -w 1 14 | xargs -P4 -I{} sh -c 'K="'"$1"'" bash /home/claude/scripts/v2/exporta.sh {} > /tmp/ex_{}_'$2'.txt 2>&1'
