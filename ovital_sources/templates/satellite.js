// Read-only imagery queries. No third-party scripts or credentials.
function mountSatellite(index, map) {
  const $ = id => document.getElementById(id);
  const dialog=$('satDialog'), output=$('satRows'), status=$('satStatus'), help=$('satHelp');
  const iso=d=>new Date(d).toISOString().slice(0,10);
  const lag=day=>Math.floor((Date.now()-Date.parse(day+'T00:00:00Z'))/86400000);
  const dayOK=day=>/^\d{4}-\d\d-\d\d$/.test(day)&&Number.isFinite(Date.parse(day))&&iso(day)===day;
  const node=(tag,text,cls='')=>{const n=document.createElement(tag);n.textContent=text;n.className=cls;return n;};
  const link=(label,url)=>{
    const a=node('a',label,'btn');a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;
  };
  const button=(label,click)=>{const b=node('button',label,'btn');b.onclick=click;return b;};
  function card(title,headline,details,warn=false){
    const el=node('div','','atlasCard'+(warn?' satWarn':''));
    const actions=node('div','','btn-row');
    el.append(node('span',title,'tag'),node('strong',headline),node('div',details,'meta'),actions);
    output.append(el);return actions;
  }
  let mode='daily',epoch=0,controller,lastSearch;
  function cancel(){epoch++;controller?.abort();}
  function reset(){
    cancel();output.replaceChildren();status.textContent='';help.textContent='';
  }
  async function request(url,signal){
    const r=await fetch(url,{signal,credentials:'omit',referrerPolicy:'no-referrer'});
    if(!r.ok)throw Error('HTTP '+r.status);
    const j=await r.json();
    if(j.error)throw Error('服务暂不可用');
    return j;
  }
  const world=SOURCES.find(s=>s.map_id===215&&s.host==='server.arcgisonline.com');
  const key=s=>s.host==='wayback.maptiles.arcgis.com'&&s.url_path.match(/\/tile\/(\d+)\//)?.[1];
  const archive=SOURCES.filter(key).sort((a,b)=>release(b).localeCompare(release(a)));
  function release(s){return s.imagery?.release_date||s.name.match(/\d{4}-\d\d-\d\d/)?.[0]||'';}
  function byId(id){return SOURCES.find(s=>s.map_id===Number(id));}
  for(const select of [$('satA'),$('satB')]){
    if(select.id==='satB')select.add(new Option('不对比',''));
    for(const s of [world,...archive].filter(Boolean))
      select.add(new Option(s===world?'215 · 当前 Esri':s.map_id+' · 发布 '+(release(s)||'未知'),s.map_id));
  }
  if(archive.length)$('satB').value=String((archive.find(s=>release(s)?.slice(0,4)<String(new Date().getUTCFullYear()))||archive[0]).map_id);
  for(const [i,[name]] of index.points.entries())$('satCity').add(new Option(name,i));
  const loc=()=>[$('satX').valueAsNumber,$('satY').valueAsNumber];
  function setPoint(x,y){
    $('satX').value=x;$('satY').value=y;
    const id=index.points.findIndex(p=>p[1]===x&&p[2]===y);
    $('satCity').value=id<0?'':String(id);
  }
  setPoint(...index.points[0].slice(1));
  function daily(){
    const rows=SOURCES.filter(s=>s.host==='gibs.earthdata.nasa.gov'&&s.url_path.includes('_CorrectedReflectance_'))
      .map(s=>({...s,day:s.imagery?.product_date})).concat(index.backups.map(s=>({...s,day:s.imagery_date,fixed:true})))
      .sort((a,b)=>(b.day||'').localeCompare(a.day||'')||Number(a.fixed||0)-Number(b.fixed||0));
    const group=s=>s.fixed?(s.dynamic_id===272?'true':'false'):s.url_path.includes('TrueColor')?'true':
      s.url_path.includes('M3-I3-M11')?'M3':s.url_path.includes('M11-I2-I1')?'M11':'false';
    const best=s=>rows.find(t=>group(t)===group(s)&&dayOK(t.day)&&lag(t.day)>=0&&lag(t.day)<=2&&!t.health?.grace);
    const use=s=>{
      dialog.close();
      if(s.fixed)window.qualityTools?.nasa();
      else openSourceQr(s.map_id);
    };
    status.textContent='按 UTC 产品日排序 · 超过 2 天提醒 · 只为同类波段推荐已验证的较新备用源';
    if(index.download&&index.bundle?.length&&index.bundle.every(r=>dayOK(r.day)&&lag(r.day)>=0&&lag(r.day)<=2)){
      const a=link('下载优选包','data:application/octet-stream;base64,'+index.download);
      a.download='satellite-'+index.date+'.ovmap';
      card('自动优选 · 每种波段一个','按实测日期选择图源',index.bundle.map(r=>r.band+' · '+r.map_id).join(' / ')).append(a);
    }
    for(const s of rows){
      const known=dayOK(s.day)&&lag(s.day)>=0;
      const stale=!known||lag(s.day)>2||s.health?.grace;
      const title=known?s.day+' · '+(stale?'时效提醒 · ':'')+lag(s.day)+' 天前':'产品日未核实';
      const details=s.fixed?'固定日期，更新需重新导入':(s.health?.grace?'宽限保留 · ':'')+
        (s.imagery?.regions?.join('、')||'未核实区域')+' · 检测 '+(s.imagery?.checked||'未知');
      const a=card(s.map_id+' · '+s.name,title,details,stale);
      const alt=best(s);
      if(stale&&alt&&alt!==s)a.append(button('备用 '+alt.map_id+' · '+alt.day,()=>use(alt)));
      a.append(button(s.fixed?'备用包':'二维码',()=>use(s)));
      if(!s.fixed)a.append(button('地图',()=>{dialog.close();map.preview(s.map_id);}));
    }
    if(!rows.length)status.textContent='本轮没有可用的每日影像。';
    help.textContent='来源 NASA GIBS · NOAA VIIRS / MODIS Aqua。日期来自抽样返回，云层与覆盖随位置变化。动态源导入后由上游更新。';
  }
  function selectMode(next){
    reset();mode=next;
    for(const b of $('satModes').children){
      b.classList.toggle('primary',b.dataset.sat===mode);b.setAttribute('aria-pressed',b.dataset.sat===mode);
    }
    $('satPoint').hidden=mode==='daily';$('satVersions').hidden=mode!=='esri';$('satFilters').hidden=mode!=='s2';
    if(mode==='daily')daily();
    else if(mode==='s2')cached();
    else status.textContent='选择版本或在地图点击取点。拍摄时间按点位查询，版本日期仅表示发布。';
  }
  function show(next='daily',xy,ids=[]){
    if(xy)setPoint(...xy);
    if(ids.length){
      const valid=ids.filter(id=>[...$('satA').options].some(o=>o.value===String(id)));
      if(valid.length){$('satA').value=valid[0];$('satB').value=valid[1]||'';}
    }
    selectMode(next);if(!dialog.open)dialog.showModal();dialog.scrollTop=0;
  }
  function validPoint(){
    const [x,y]=loc();
    if(Math.abs(x)<=180&&Math.abs(y)<=85.05113)return true;
    status.textContent='请输入有效经纬度，经度 ±180，纬度 ±85.05113。';return false;
  }
  async function esri(s,xy,signal){
    const url=s===world?'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer':index.versions?.[key(s)];
    if(!url||s!==world&&!/^https:\/\/metadata\.maptiles\.arcgis\.com\/arcgis\/rest\/services\/World_Imagery_Metadata_\d{4}_r\d+\/MapServer$/i.test(url))
      return {message:'此版本暂无元数据服务'};
    const params=new URLSearchParams({geometry:xy.join(','),geometryType:'esriGeometryPoint',inSR:4326,outFields:'SRC_DATE,SRC_RES',returnGeometry:false,f:'json'});
    for(const level of (s===world?[3,2]:[4,5,6,7])){
      const data=await request(url+'/'+level+'/query?'+params,signal);
      const results=[];
      for(const f of data.features||[]){
        const row=f.attributes||{},day=String(row.SRC_DATE).replace(/^(\d{4})(\d\d)(\d\d)$/,'$1-$2-$3');
        if(dayOK(day)&&lag(day)>=0)results.push({day,res:Number(row.SRC_RES)>0?Number(row.SRC_RES)+' 米':'分辨率未知'});
      }
      if(results.length)return {results,level};
    }
    return {message:'该点没有可核实的拍摄日期'};
  }
  function renderEsri(s,r){
    const label=s.map_id+' · '+(s===world?'当前 Esri':'发布 '+(release(s)||'未知'));
    if(!r.results)return card(label,r.message,'不采用发布日推算拍摄日。',true);
    const distinct=new Set();
    for(const item of r.results){
      if(distinct.has(item.day+item.res))continue;
      distinct.add(item.day+item.res);
      const days=lag(item.day);
      card(label,item.day+' · '+item.res,'元数据层 '+r.level+' · '+days+' 天前'+(days>365?' · 已超过一年':''),days>365);
    }
  }
  function cog(id){
    const match=/^(S2[ABC])_(\d{2})([A-Z])([A-Z]{2})_(\d{4})(\d\d)\d\d_\d+_L2A$/.exec(id);
    if(!match)return '';
    const [,,zone,band,tile,year,month]=match;
    return 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/'+
      [Number(zone),band,tile,year,Number(month),id,'TCI.tif'].join('/');
  }
  function renderS2(items,info){
    output.replaceChildren();
    const days=Number($('satDays').value),threshold=Number($('satCloud').value);
    const records=items.filter(([stamp,cover,id])=>typeof stamp==='string'&&dayOK(stamp.slice(0,10))&&
        lag(stamp.slice(0,10))>=0&&lag(stamp.slice(0,10))<days&&typeof cover==='number'&&cover>=0&&cover<=100&&cog(id))
      .sort((a,b)=>Date.parse(b[0])-Date.parse(a[0])||a[1]-b[1]);
    const clear=records.filter(r=>r[1]<=threshold);
    status.textContent=info+' · '+records.length+' 景 · 符合云量 '+clear.length+' 景';
    function scene(label,r){
      if(!r){card(label,'没有符合条件的影像','尝试放宽云量或增加天数。',true);return;}
      const [stamp,cover,id]=r;
      const a=card(label,stamp.slice(0,10)+' · 云量 '+Number(cover.toFixed(3))+'%',id+' · 10 米真彩色',cover>threshold);
      a.append(link('原始 TIF（大文件）',cog(id)),link('影像元数据','https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'+id));
    }
    scene('最新影像 · 不限云量',records[0]);
    scene('最近低云 · ≤ '+threshold+'%',clear[0]);
    for(const r of clear.slice(1))scene('其他符合条件的影像',r);
    help.textContent='整景云量不保证点位无云。原始 COG 可能很大，非 XYZ 瓦片。建议按范围裁剪，重投影至 EPSG:3857，再按 XYZ 切片。';
    help.append(link('切片方法','https://gdal.org/en/stable/programs/gdal_raster_tile.html'),
      link('Copernicus 数据许可','https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice'));
  }
  function cached(prefix=''){
    const [x,y]=loc();
    if(!prefix&&lastSearch?.key===loc().join(',')&&lastSearch.days>=Number($('satDays').value)){
      renderS2(lastSearch.rows,lastSearch.label);return;
    }
    const point=index.points.find(p=>p[1]===x&&p[2]===y);
    const record=point&&index.cities?.find(c=>c.name===point[0]);
    if(!record||record.unavailable&&!record.items.length){
      status.textContent=prefix+'此点无城市索引，请联网查询。';return;
    }
    renderS2(record.items,prefix+point[0]+' · 索引 '+(record.cached||index.date)+(record.partial?' · 部分结果':''));
  }
  async function query(){
    reset();if(!validPoint())return;
    const token=epoch,xy=loc(),today=iso(Date.now());
    controller=new AbortController();
    const job=controller,timer=setTimeout(()=>job.abort(),25000);
    status.textContent='正在查询 '+xy.join(', ')+' …';
    try{
      if(mode==='esri'){
        const selected=[...new Set([$('satA').value,$('satB').value].filter(Boolean))].map(byId).filter(Boolean);
        if(!selected.length){status.textContent='没有可查询的 Esri 图层';return;}
        const r=await Promise.allSettled(selected.map(s=>esri(s,xy,job.signal)));
        if(token!==epoch)return;
        status.textContent='WGS84 '+xy.join(', ')+' · 高分辨率优先，按可用元数据逐级回查';
        selected.forEach((s,i)=>renderEsri(s,r[i].value||{message:'查询失败，请检查网络或稍后重试'}));
        help.textContent='来源 Esri World Imagery。结果仅代表所选点位。不同层级或相邻区域可能使用不同日期的影像。';
      }else{
        const start=iso(Date.now()-(Number($('satDays').value)-1)*86400000);
        const p=new URLSearchParams({collections:'sentinel-2-l2a',intersects:JSON.stringify({type:'Point',coordinates:xy}),
          datetime:start+'T00:00:00Z/'+today+'T23:59:59Z',limit:'100'});
        const r=await request('https://earth-search.aws.element84.com/v1/search?'+p,job.signal);
        if(token!==epoch)return;
        const rows=r.features.filter(f=>f.assets?.visual).map(f=>[f.properties.datetime,f.properties['eo:cloud_cover'],f.id]);
        const label='Earth Search · UTC '+today+(r.features.length>=100&&r.links?.some(l=>l.rel==='next')?' · 部分结果':'');
        lastSearch={rows,label,key:xy.join(','),days:Number($('satDays').value)};
        renderS2(rows,label);
      }
    }catch{
      if(token===epoch){
        if(mode==='s2')cached('在线检索失败 · ');
        else status.textContent='查询失败，请稍后重试。';
      }
    }finally{clearTimeout(timer);}
  }
  function changed(){
    reset();
    if(mode==='s2')cached();
    else status.textContent='条件已变更，请查询。';
  }
  $('satCity').onchange=()=>{
    const p=index.points[$('satCity').value];
    if(p)setPoint(p[1],p[2]);changed();
  };
  for(const id of ['satX','satY'])$(id).oninput=()=>{$('satCity').value='';changed();};
  for(const id of ['satDays','satCloud','satA','satB'])$(id).onchange=changed;
  for(const b of $('satModes').children)b.onclick=()=>selectMode(b.dataset.sat);
  $('satPick').onclick=()=>{if(validPoint()){dialog.close();map.pick(mode,loc(),Number($('satA').value),Number($('satB').value));}};
  $('satCompare').onclick=()=>{
    if(!validPoint())return;
    const a=Number($('satA').value),b=Number($('satB').value);
    if(!a||!b||a===b){status.textContent='请选择两个不同的版本';return;}
    dialog.close();map.compare(a,b,loc());
  };
  $('satQuery').onclick=query;
  dialog.addEventListener('close',cancel);
  $('satLaunch').onclick=()=>show();
  return (next,xy,ids)=>{show(next,xy,ids);query();};
}
