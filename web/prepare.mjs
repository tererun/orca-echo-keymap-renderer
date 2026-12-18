import {copyFileSync, mkdirSync} from 'node:fs';
const out='public/runtime/';
mkdirSync(out,{recursive:true});
for(const file of ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json'])
  copyFileSync(`node_modules/pyodide/${file}`,out+file);
for(const file of ['keycodes.py','render.py','layout.json','launcher.json'])
  copyFileSync('../scripts/'+file,out+file);
