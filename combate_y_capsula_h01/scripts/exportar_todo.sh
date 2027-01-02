# exportar_todo.sh loco|cap : body (bpy) -> cara -> revisar
cd /home/claude/work; P="/home/claude/bpyenv/bin/python -I"; export EXD=/home/claude/work/EXC/
if [ $1 = loco ]; then n=humano_01_locomocion_captura; L="M/capas:(Add_Hit|Breath|Look)"; J=clips.json; else n=humano_01_capsula; L="M/capas:(Breath|Look)"; J=clips_capsula.json; fi
[ -n "$SIN_CUERPO" ] || $P ../scripts/deliver5.py FC/base_2k_cara.blend $PWD/K2/body/$n K2/$1:. "$L" > /tmp/k2_$1.txt 2>&1; grep -E "^ERROR [A-CE-Z]|EXPORTED|Traceback|Error:" /tmp/k2_$1.txt | head
$P ../scripts/cc_export.py K2/body/$n.glb K2/out/$n.glb $EXD$J | tail -1 | cut -c1-260
$P ../scripts/ex_check.py K2/body/$n.glb K2/out/$n.glb K2/dat/cara_$n.json 2>&1 | tail -2 | cut -c1-500
(cd /home/claude/nv; node -e "
const v=require('gltf-validator'),fs=require('fs');v.validateBytes(new Uint8Array(fs.readFileSync('/home/claude/work/K2/out/$n.glb')),{maxIssues:50}).then(r=>{fs.writeFileSync('/home/claude/work/K2/dat/gltf_validator_$n.json',JSON.stringify(r,null,1));console.log('validador $n',r.issues.numErrors,'errores',r.issues.numWarnings,'avisos',[...new Set(r.issues.messages.map(m=>m.code))].join())})")
ls -la K2/out/$n.glb; echo FIN $1
