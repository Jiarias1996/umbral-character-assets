# three deliveries with every clip, the layers and the face. M = merged npz + M/ex (face data)
cd /home/claude/work; P="/home/claude/bpyenv/bin/python -I"; export EXD=/home/claude/work/M/ex/; mkdir -p M/body M/out M/dat
one(){ [ -n "$SOLO" ] && [ "$SOLO" != $1 ] && return;  $P ../scripts/deliver5.py FC/base_2k_cara.blend $PWD/M/body/$1 "${@:4}" > /tmp/m_$1.txt 2>&1; grep -E "^ERROR [A-CE-Z]|EXPORTED|Traceback|Error:" /tmp/m_$1.txt
$P ../scripts/ex_export.py M/body/$1.glb M/out/$1.glb $EXD/clips.json | tail -1 | cut -c1-200
$P ../scripts/ex_check.py M/body/$1.glb M/out/$1.glb M/dat/cara_$1.json | tail -2 | cut -c1-400; $P ../scripts/glball2.py M/out/$1.glb $2 $3 M/dat/glb_$1.json
(cd /home/claude/nv; node -e "
const v=require('gltf-validator'),fs=require('fs');v.validateBytes(new Uint8Array(fs.readFileSync('/home/claude/work/M/out/$1.glb')),{maxIssues:50}).then(r=>{fs.writeFileSync('/home/claude/work/M/dat/gltf_validator_$1.json',JSON.stringify(r,null,1));console.log('validador $1',r.issues.numErrors,'errores',r.issues.numWarnings,'avisos',[...new Set(r.issues.messages.map(m=>m.code))].join())})")
$P ../scripts/ex_face.py M/body/$1.blend M/out/$1.blend $EXD/clips.json 2>&1 | grep -E "^OK|Error|line [0-9]"; }
L="M/capas:(Add_Hit|Breath|Look)"
one humano_01_locomocion_captura M/cmp - M/cmp:. "$L" & one humano_01_pistola N/arm Pistol_Low_,Pistol_Aim_ N/arm:Pistol "M/capas:Add_Pistol" "$L" & one humano_01_escopeta N/arm Shotgun_Low_,Shotgun_Aim_ N/arm:Shotgun "M/capas:Add_Shotgun" "$L" & wait
ls -la M/out
