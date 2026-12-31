// Personal Mapbox tools. Keep credentials out of generated artifacts and storage.
function mountMapbox(records){
  const el=id=>document.getElementById('mb'+id);
  const panel=document.getElementById('mapbox');
  if(!records.length){panel.hidden=true;return;}
  const lang=document.getElementById('locale').value;
  const t=[
    "费用",
    "单点检测",
    "多城抽测",
    "分屏对比",
    "清除",
    "停止",
    "请填写公开令牌",
    "疑似空白",
    "非图片",
    "网络或解码异常",
    "令牌或权限受限",
    "请求受限",
    "从本机请求瓦片，可能计费。文件和二维码含令牌，勿分享。双倍尺寸仅支持文件导入",
    "生成失败",
    "已停止"
  ];
  const points=satelliteIndex.points;
  const style=el('Style'),city=el('City'),input=el('Token'),status=el('Status'),code=el('Code');
  const current=()=>records[style.selectedIndex];
  const template=()=>KEYED.find(k=>k.provider==='Mapbox'&&k.map_id===current().id);
  const point=()=>points[city.selectedIndex];
  for(const r of records){
    const k=KEYED.find(v=>v.provider==='Mapbox'&&v.map_id===r.id);
    style.add(new Option(r.id+' · '+(lang.startsWith('zh')?k.name:k.notes),r.id));
  }
  points.forEach(([name],i)=>city.add(new Option(name,i)));
  ['Cost','Test','Batch','Compare','Clear'].forEach((key,i)=>el(key).textContent=t[i]);
  el('Notice').textContent=t[12];
  const batch=()=>el('Batch').textContent=t[2]+' × '+points.length;
  let running=null;
  function reset(){
    running?.abort();running=null;batch();
    code.hidden=true;code.removeAttribute('src');
    status.textContent=el('Log').textContent='';
    el('QR').disabled=!current().qr;
  }
  function clear(){input.value='';reset();}
  input.oninput=style.onchange=city.onchange=reset;
  el('Clear').onclick=clear;
  panel.ontoggle=()=>{if(!panel.open)clear();};
  addEventListener('pagehide',()=>{
    clear();
    if(document.getElementById('mapBox').open)document.getElementById('mapBox').close();
  });
  function reveal(){if(location.hash==='#mapbox')panel.open=true;}
  addEventListener('hashchange',reveal);reveal();reset();
  function path(){
    reset();
    const token=input.value.trim();
    if(!/^pk\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(token)){
      status.textContent=ovitalText(t[6])+' (pk.…)';return '';
    }
    return template().url_path.replace('YOUR_MAPBOX_TOKEN',token);
  }
  const tile=(url,x,y,z)=>'https://api.mapbox.com'+url.replace('{$z}',z).replace('{$x}',x).replace('{$y}',y);
  el('Compare').onclick=()=>{
    const url=path();if(!url)return;
    const k=template();
    atlas.comparePrivate({...k,projection_code:0,region:'global',tile:(x,y,z)=>tile(url,x,y,z)},point().slice(1));
  };
  const bytes=s=>new TextEncoder().encode(s);
  el('QR').onclick=()=>{
    const url=path();if(!url||!current().qr)return;
    const ul=btoa(url).replaceAll('+','_').replaceAll('/','-').replace(/=+$/,'');
    try{code.src=qrApiUrl(current().qr+'&ul='+ul);code.hidden=false;}
    catch{status.textContent=t[13];}
  };
  async function ovmap(r,url){
    // Replace the length-prefixed URL, preserving the project's native record layout.
    const raw=Uint8Array.from(atob(r.record),c=>c.charCodeAt(0));
    const original=template().url_path;
    const at=String.fromCharCode(...raw).indexOf(original);
    if(at<4)throw Error('record');
    const record=new Uint8Array(await new Blob([raw.slice(0,at),bytes(url),raw.slice(at+original.length)]).arrayBuffer());
    const view=new DataView(record.buffer);
    view.setUint32(0,record.length-8,true);
    view.setUint32(at-4,url.length,true);
    const stream=new Blob([record]).stream().pipeThrough(new CompressionStream('deflate'));
    const body=await new Response(stream).arrayBuffer();
    const header=new DataView(new ArrayBuffer(24));
    [0x4f69764f,24+body.byteLength,record.length,104,100,0].forEach((v,i)=>header.setUint32(4*i,v,true));
    return new Blob([header.buffer,body],{type:'application/octet-stream'});
  }
  el('File').onclick=async()=>{
    const url=path();if(!url)return;
    const r=current();
    try{
      const blob=await ovmap(r,url);
      if(current()!==r||!input.value||!url.endsWith('='+input.value.trim()))return;
      const a=document.createElement('a');
      a.href=URL.createObjectURL(blob);a.download='Mapbox-'+r.id+'.ovmap';a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),1000);
    }catch{status.textContent=t[13];}
  };
  async function probe(url,[name,lon,lat],signal){
    const x=Math.floor((lon+180)/360*4096);
    const y=Math.floor((1-Math.asinh(Math.tan(lat*Math.PI/180))/Math.PI)*2048);
    const controller=new AbortController();
    const stop=()=>controller.abort();
    signal.addEventListener('abort',stop,{once:true});
    const timer=setTimeout(stop,10000);
    let bitmap;
    try{
      const response=await fetch(tile(url,x,y,12),{signal:controller.signal,cache:'no-store',
        credentials:'omit',referrerPolicy:'strict-origin',redirect:'error'});
      const n=response.status;
      if(n===401||n===403)return [n+' '+t[10],true];
      if(n===429)return [n+' '+t[11],true];
      if(!response.ok)return ['HTTP '+n,n===404||n>=500];
      if(!/^image\/(jpeg|png|webp)/i.test(response.headers.get('content-type')||''))return [t[8],true];
      bitmap=await createImageBitmap(await response.blob());
      const canvas=document.createElement('canvas');canvas.width=canvas.height=32;
      const ctx=canvas.getContext('2d');
      ctx.drawImage(bitmap,0,0,32,32);
      const pixels=ctx.getImageData(0,0,32,32).data;
      const flat=pixels.every((v,i)=>Math.abs(v-pixels[i%4])<3);
      return [flat?t[7]:'OK '+bitmap.width+'×'+bitmap.height,false,!flat];
    }catch{return [t[9]];}
    finally{clearTimeout(timer);signal.removeEventListener('abort',stop);bitmap?.close();}
  }
  async function run(multi){
    if(running){running.abort();running=null;batch();status.textContent=t[14];return;}
    const url=path();if(!url)return;
    const list=multi?points:[point()];
    const controller=running=new AbortController();
    el('Batch').textContent=t[5];
    let count=0,ok=0;
    for(const p of list){
      const start=performance.now();
      const [message,halt,valid]=await probe(url,p,controller.signal);
      if(running!==controller)return;
      count++;if(valid)ok++;
      el('Log').textContent+=p[0]+' · '+ovitalText(message)+' · '+Math.round(performance.now()-start)+' ms\n';
      status.textContent='Z12 · '+count+'/'+list.length+' · OK '+ok;
      if(halt)break;
    }
    running=null;batch();
  }
  el('Batch').onclick=()=>run(true);
  el('Test').onclick=()=>run(false);
}
