const v=require('gltf-validator');const fs=require('fs');
v.validateBytes(new Uint8Array(fs.readFileSync(process.argv[2]))).then(r=>{const i=r.issues;console.log(JSON.stringify({errors:i.numErrors,warnings:i.numWarnings,infos:i.numInfos,hints:i.numHints,messages:i.messages.slice(0,12).map(m=>[m.severity,m.code,m.message.slice(0,120)])}))}).catch(e=>console.log('ERR',e));
