import React, {useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {NextUIProvider,Button,Spinner} from '@nextui-org/react';
import {zipSync,strToU8} from 'fflate';
import './style.css';

const worker=new Worker('./worker.js');
const uri=s=>'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(s);
function download(blob,name){
  const link=document.createElement('a');
  link.href=URL.createObjectURL(blob);link.download=name;
  document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
}
async function png(svg){
  const image=new Image();image.src=uri(svg);await image.decode();
  const canvas=document.createElement('canvas');canvas.width=image.naturalWidth;canvas.height=image.naturalHeight;
  canvas.getContext('2d').drawImage(image,0,0);
  return new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error()),'image/png'));
}
function validate(data){
  if(data?.id!=null&&data.id!==875824269)throw Error('Orca echo JP 用のファイルを選択してください。');
  const valid=x=>Number.isInteger(x)&&x>=0&&x<=65535;
  if(!Array.isArray(data?.keymap)||!data.keymap.length||data.keymap.length>32||
      !data.keymap.every(layer=>Array.isArray(layer)&&layer.length<=56&&layer.every(k=>valid(k?.row)&&valid(k.col)&&valid(k.val)))||
      !['tapHold','knobs'].every(key=>data[key]===undefined||Array.isArray(data[key])&&data[key].every(item=>item&&Object.values(item).every(valid))))
    throw Error('Keychron Launcher から書き出したキーマップ JSON を選択してください。');
  return {keymap:data.keymap,knobs:data.knobs,tapHold:data.tapHold};
}
function App(){
  const input=useRef(),seq=useRef(0);
  const [layers,setLayers]=useState([]),[idx,select]=useState(0),[name,setName]=useState('');
  const [busy,setBusy]=useState(''),[error,setError]=useState(''),[drag,setDrag]=useState(false);
  const active=layers[idx];
  const half=(side)=>active ? uri(active.replace('viewBox="-38 -68 735 328" width="1470" height="656"',
    `viewBox="${side==='left'?'-30':'330'} -27 360 275" width="720" height="550"`)) : `./runtime/${side}.svg`;
  async function load(file){
    if(!file||busy)return;
    const id=++seq.current;
    setError('');setBusy('描画中… 初回のみエンジンを読み込みます。');
    try{
      if(file.size>2*1024*1024)throw Error('2 MB 以下の JSON を選択してください。');
      const config=validate(JSON.parse(await file.text()));
      worker.onerror=()=>{setError('描画エンジンを起動できませんでした。');setBusy('')};
      worker.onmessage=({data})=>{
        if(data.id!==seq.current)return;
        setBusy('');if(data.error){setError(data.error);return}
        select(0);setLayers(data.svg);setName(file.name);
      };
      worker.postMessage({config,id});
    }catch(e){setBusy('');setError(e instanceof SyntaxError?'JSON の形式を確認してください。':e.message)}
  }
  async function save(type){
    setError('');setBusy('書き出し中…');
    try{
      if(type==='svg')download(new Blob([active],{type:'image/svg+xml'}),`layer-${idx}.svg`);
      if(type==='png')download(await png(active),`layer-${idx}.png`);
      if(type==='all'){
        const files={};
        for(const [i,s] of layers.entries()){
          files[`layer-${i}.svg`]=strToU8(s);
          files[`layer-${i}.png`]=new Uint8Array(await (await png(s)).arrayBuffer());
        }
        download(new Blob([zipSync(files,{level:1})],{type:'application/zip'}),'orca-echo.zip');
      }
    }catch{setError('画像を保存できませんでした。もう一度お試しください。')}finally{setBusy('')}
  }
  const disabled=!!busy||!active;
  return <main onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={e=>{if(!e.currentTarget.contains(e.relatedTarget))setDrag(false)}} onDrop={e=>{e.preventDefault();setDrag(false);load(e.dataTransfer.files[0])}}>
    <header><h1><svg viewBox="0 0 36 24" width="36" fill="currentColor" aria-hidden="true"><path d="M1 5h4v14H1zm6-3h4v17H7zm6 2h4v17h-4zm6 0h4v17h-4zm6-2h4v17h-4zm6 3h4v14h-4z"/></svg>Orca echo <span>/ Keymap Generator</span></h1><a href="https://github.com/tererun/orca-echo-keymap-renderer">GitHub ↗</a></header>
    <section className={'load '+(drag?'drag':'')}>
      <div><strong id="filename">{name||'キーマップを読み込む'}</strong><p>Keychron Launcher の JSON を選択、またはここにドロップ</p></div>
      <input ref={input} hidden type="file" accept=".json,application/json" onChange={e=>{load(e.target.files[0]);e.target.value=''}}/>
      <Button isDisabled={!!busy} onPress={()=>input.current.click()} radius="sm" className="bg-white text-black font-semibold h-11 px-6">↑　JSON を選択</Button>
    </section>
    {error&&<p role="alert">{error}</p>}
    <nav aria-label="レイヤー"><span>{active?'LAYER':'SAMPLE'}</span>{layers.map((_,i)=><Button key={i} id={'layer'+i} aria-pressed={idx===i} onPress={()=>select(i)} className={'min-w-11 h-11 '+(idx===i?'bg-white text-black':'bg-transparent text-gray-300')} radius="sm">{String(i).padStart(2,'0')}</Button>)}{busy&&<span role="status"><Spinner size="sm" color="white"/>{busy}</span>}</nav>
    <figure><div className="halves">{['left','right'].map(side=><img key={side} alt={side==='left'?'左手':'右手'} src={half(side)}/>)}</div><img className="whole" src={active?uri(active):'./runtime/sample.svg'} alt={active?`レイヤー ${idx}`:'サンプル配列'}/></figure>
    <footer><p>JSON はブラウザ内で処理し、外部に送信しません。</p><div className="actions">
      <Button radius="sm" variant="bordered" id="svg" isDisabled={disabled} onPress={()=>save('svg')}>↓ SVG</Button>
      <Button radius="sm" variant="bordered" id="png" isDisabled={disabled} onPress={()=>save('png')}>↓ PNG</Button>
      <Button radius="sm" id="all" className="bg-white text-black" isDisabled={disabled} onPress={()=>save('all')}>↓ 全レイヤー ZIP</Button>
    </div></footer>
  </main>
}
createRoot(document.getElementById('root')).render(<NextUIProvider><App/></NextUIProvider>);
