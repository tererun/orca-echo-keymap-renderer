const base = new URL('./runtime/', self.location.href).href;
async function init() {
  importScripts(base+'pyodide.js');
  const py = await loadPyodide({indexURL:base});
  await Promise.all(['render.py','keycodes.py','layout.json','launcher.json'].map(async name=>{
    const res=await fetch(base+name);
    if(!res.ok) throw Error(name);
    py.FS.writeFile(name,await res.text());
  }));
  py.runPython(`import render, json`);
  return py;
}
let engine;
onmessage=async ({data})=>{
  const {id,config}=data;
  try{
    const py=await (engine??=init());
    py.globals.set('source',JSON.stringify(config));
    try {
      const svg=JSON.parse(py.runPython('json.dumps(render.generate(json.loads(source)))'));
      postMessage({id,svg});
    } finally {py.globals.delete('source')}
  }catch(e){ console.error(e);postMessage({id,error:'描画できませんでした。ページを再読み込みして、JSON を確認してください。'}); }
};
