// Local library and display settings. No credentials or tile URLs go into storage.
window.atlas = (() => {
  const $ = id => document.getElementById(id);
  const source = id => SOURCE_BY_ID[Number(id)];
  const quality = id => window.qualityTools?.record(id);
  function loadPreview(img,url,id){
    if(window.qualityTools?.loadTile)window.qualityTools.loadTile(img,url,id);
    else img.src=url;
  }
  const node = (tag, text, cls) => {
    const el = document.createElement(tag);
    el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  const button = (title, fn, cls='btn') => {
    const el = node('button', title, cls);
    el.onclick = fn;
    return el;
  };
  function load(key, fallback) {
    try { return JSON.parse(localStorage.getItem('atlas.'+key)) ?? fallback; }
    catch { return fallback; }
  }
  function save(key, data) {
    try { localStorage.setItem('atlas.'+key, JSON.stringify(data)); }
    catch { $('saveStatus').textContent = '浏览器未允许保存，当前更改只在本页生效。'; }
  }
  const state = load('filters', {});
  const stars = new Map(load('favorites', []).filter(([id])=>source(id)));
  let recent = load('recent', []).filter(source);
  let scope = '', cards = state.cards ?? matchMedia('(max-width:860px)').matches;
  let visible = [], limit = 24;
  const local = new Map();
  const fields = ['routeFilter','catFilter','projFilter','originFilter','sortFilter','groupSelect','speed','reliable','zoomMin','gradeFilter','areaFilter'];
  const scheme = matchMedia('(prefers-color-scheme:light)');
  let tone = load('theme','auto');
  function paint() {
    document.documentElement.dataset.tone = tone === 'auto' ? (scheme.matches ? 'light' : 'dark') : tone;
    const theme = $('themeBtn');
    theme.textContent = ({auto:'◐',light:'☀',dark:'☾'})[tone];
    theme.title = '当前主题：' + ({auto:'跟随系统',light:'浅色',dark:'深色'})[tone] + '，点击切换';
    theme.setAttribute('aria-label',theme.title);
  }
  paint();
  scheme.addEventListener('change',paint);
  function remember(id) {
    recent = [id,...recent.filter(x=>x!==id)].slice(0,30);
    save('recent',recent);
  }
  function groups() {
    const select = $('groupSelect'), old = select.value;
    select.replaceChildren(new Option('所有分组',''));
    for (const g of new Set(stars.values())) select.add(new Option(g,g));
    select.value = old;
    $('favBtn').textContent = '★ 收藏 '+stars.size;
  }
  function updateStars() {
    save('favorites',[...stars]);
    groups();
    render();
  }
  function star(id) {
    if (stars.has(id)) stars.delete(id);
    else stars.set(id,$('groupSelect').value || '默认');
    updateStars();
  }
  $('groupPick').onclick = () => {
    const g = $('newGroup').value.trim();
    if (!g || !selectedSources.size) return showToast('请先勾选图源并输入分组名称');
    selectedSources.forEach(id => stars.set(id,g));
    updateStars();
    showToast('已加入 '+g);
  };
  $('exportFav').onclick = () => downloadTextFile('ovital-favorites.json',JSON.stringify({version:1,items:[...stars]},null,2));
  $('importFav').onclick = () => $('readFav').click();
  $('readFav').onchange = async e => {
    const file = e.target.files[0];
    if (!file) return;
    try {
      if (file.size>200000) throw Error();
      const obj = JSON.parse(await file.text());
      if (obj.version!==1 || !Array.isArray(obj.items)) throw Error();
      const found = obj.items.filter(r=>Array.isArray(r) && Number.isInteger(r[0]) && source(r[0])
        && typeof r[1]==='string' && r[1].trim() && r[1].length<=24);
      for (const [id,g] of found) stars.set(id,g.trim());
      updateStars();
      showToast('已合并 '+found.length+' 项，忽略 '+(obj.items.length-found.length)+' 项');
    } catch { showToast('请使用本页导出的收藏 JSON 文件'); }
    e.target.value = '';
  };
  $('clearRecent').onclick = () => {recent=[];save('recent',recent);render();};
  function reset() {
    scope='';
    for (const k of fields.slice(5)) $(k).value='';
    $('dockQuery').value='';
    limit=24;
  }
  function inArea(s){
    return !$('areaFilter').value||s.region==='global'||s.region===$('areaFilter').value;
  }
  function accept(s) {
    if(!inArea(s)||($('gradeFilter').value&&quality(s.map_id)?.grade!==$('gradeFilter').value))return false;
    const id=s.map_id, r=quality(id), group=$('groupSelect').value;
    if (scope==='saved' && !stars.has(id) || scope==='recent' && !recent.includes(id)) return false;
    if (group && stars.get(id)!==group) return false;
    const speed=$('speed').value, rate=Number($('reliable').value);
    if (speed==='local' ? !local.has(id) : speed && (s.health.latency_ms??Infinity)>Number(speed)) return false;
    if (rate && (!(r?.samples>=5) || !(r.history>=rate))) return false;
    return s.max_zoom>=Number($('zoomMin').value);
  }
  function sort(rows,mode) {
    if (mode==='device') rows.sort((a,b)=>(local.get(a.map_id)??Infinity)-(local.get(b.map_id)??Infinity));
    if (mode==='history') rows.sort((a,b)=>(quality(b.map_id)?.history??-1)-(quality(a.map_id)?.history??-1));
    if (scope==='recent' && mode==='default') rows.sort((a,b)=>recent.indexOf(a.map_id)-recent.indexOf(b.map_id));
  }
  function card(s,featured=false) {
    const id=s.map_id, q=quality(id), item=node('article','','atlasCard');
    const tag=node('div','#'+id+' · '+(s.network_route==='china-direct'?'国内候选':'海外')+' · '+s.projection.split(' ')[0],'tag');
    const favorite=button(stars.has(id)?'★ 已收藏':'☆ 收藏',()=>star(id),'btn copy-mini');
    favorite.setAttribute('aria-pressed',String(stars.has(id)));
    tag.append(favorite);
    const head=node('strong',s.name);
    const stats=['Z'+s.min_zoom+'–'+s.max_zoom,'海外 '+(s.health.latency_ms==null?'未测':s.health.latency_ms+' ms')];
    if(s.imagery?.release_date)stats.push('发布 '+s.imagery.release_date);
    if(s.imagery?.product_date)stats.push('产品日 '+s.imagery.product_date);
    if(q?.grade)stats.push('等级 '+q.grade);
    if(q?.detail_zoom)stats.push('北京细节候选 Z'+q.detail_zoom);
    if (q?.history!=null) stats.push('历史 '+(q.history*100).toFixed(1)+'%');
    if (local.has(id)) stats.push('本机 '+local.get(id)+' ms');
    const bar=node('div','','btn-row');
    bar.append(button('扫码',()=>openSourceQr(id),'btn primary'));
    if (mappable(s) && !s.is_overlay) bar.append(button('地图',()=>openMap(id)));
    if (!featured) {
      const checkbox=node('input','');
      checkbox.type='checkbox'; checkbox.checked=selectedSources.has(id);
      const select=node('label',' 勾选');
      select.prepend(checkbox);
      checkbox.onchange=()=>toggleSourceSelect(id,checkbox.checked);
      head.prepend(select,' · ');
      if (q) bar.append(button('详情',()=>qualityTools.detail(id)));
      bar.append(button('复制',()=>{remember(id);copyText(s.ovital_url);}),
        button('下载',()=>{remember(id);downloadTextFile('map-'+id+'.json',JSON.stringify(s,null,2));}));
    }
    const thumb=button('加载瓦片',()=>{
      const im=new Image();
      im.className='thumb';im.alt=s.name;im.referrerPolicy='no-referrer';
      im.onload=()=>thumb.replaceWith(im);
      im.onerror=()=>{thumb.disabled=false;thumb.textContent='加载失败 · 重试';};
      thumb.disabled=true;
      loadPreview(im,previewURL(q.preview),id);
    });
    if (q?.preview) bar.append(thumb);
    item.append(tag,head,node('div',stats.join(' · '),'meta'),bar);
    return item;
  }
  function featuredSources() {
    const list=SOURCES.filter(s=>quality(s.map_id)?.recommended&&inArea(s)&&(!$('routeFilter').value||s.network_route===$('routeFilter').value))
      .sort((a,b)=>(local.get(a.map_id)??Infinity)-(local.get(b.map_id)??Infinity)||quality(b.map_id).score-quality(a.map_id).score);
    const picks=[];
    for (const match of [
      s=>!s.is_satellite&&s.network_route==='china-direct',
      s=>s.is_satellite&&s.network_route==='china-direct',
      s=>s.is_satellite&&s.network_route==='overseas',
      s=>quality(s.map_id)?.regional?.some(p=>p.status==='pass')
    ]) {
      const item=list.find(s=>!picks.includes(s)&&match(s));
      if(item)picks.push(item);
    }
    for (const s of list) {
      if (picks.length>=4) break;
      if (!picks.some(x=>x.host===s.host)) picks.push(s);
    }
    return picks;
  }
  function shelf() {
    const items=featuredSources();
    $('featuredDeck').replaceChildren(...items.map(s=>card(s,true)));
    $('moreShelf').hidden=items.length<=2;
    if (!items.length) $('featuredDeck').textContent='暂无通过精品筛选的记录。可勾选图源进行本机测速。';
  }
  $('moreShelf').onclick=()=>{
    $('moreShelf').textContent=$('featuredDeck').classList.toggle('expanded')?'收起推荐':'展开推荐';
  };
  function showCards() {
    $('atlasCards').replaceChildren(...(cards?visible.slice(0,limit).map(s=>card(s)):[]));
    $('nextCards').hidden=!cards||limit>=visible.length;
  }
  $('nextCards').onclick=()=>{limit+=24;showCards();};
  let lastShelf='';
  function draw(rows) {
    const signature=[$('routeFilter').value,$('areaFilter').value,JSON.stringify([...local]),JSON.stringify([...stars])].join('|');
    if(signature!==lastShelf){shelf();lastShelf=signature;}
    visible=rows;
    $('dockQuery').value=$('q').value;
    $('catalog').querySelector('.table-wrap').hidden=cards;
    $('emptyList').hidden=Boolean(rows.length);
    for (const [k,on] of Object.entries({cardBtn:cards,tableBtn:!cards,favBtn:scope==='saved',recentBtn:scope==='recent'}))
      $(k).setAttribute('aria-pressed',String(on));
    showCards();
    const snapshot={cards,preset:activePreset,query:$('q').value};
    fields.forEach(id=>snapshot[id]=$(id).value);
    save('filters',snapshot);
  }
  $('allBtn').onclick=()=>resetFilters();
  $('dockQuery').oninput=e=>{syncQuery(e.target.value);renderDebounced();};
  $('dockQuery').onkeydown=e=>{if(e.key==='Enter')jumpToCatalog();};
  fields.slice(5).forEach(id=>$(id).onchange=()=>{if(id==='groupSelect') scope='';render();});
  document.addEventListener('click',e=>{
    const el=e.target.closest('[data-tool]');
    if (!el) return;
    const tool=el.dataset.tool, id=Number(el.dataset.id);
    if (tool==='theme') {
      tone=({auto:'light',light:'dark',dark:'auto'})[tone];
      paint();save('theme',tone);
    } else if (tool==='cards'||tool==='table') {
      cards=tool==='cards';render();
    } else if (tool==='recent'||tool==='saved') {
      const next=scope===tool?'':tool;
      resetFilters(true);scope=next;jumpToCatalog();
    } else if (tool==='star') star(id);
    else if (tool==='map') openMap(id);
    else if (tool==='copy') {remember(id);copyText(source(id).ovital_url);}
  });
  addEventListener('scroll',()=>{$('toTop').style.display=scrollY>620?'block':'none';},{passive:true});

  // Keep QR content on device, including private, user-generated configurations.
  function zoomQR(img) {
    $('bigImage').src=img.currentSrc||img.src;
    $('bigTitle').textContent=img.alt||'二维码原图';
    $('bigSave').href=$('bigImage').src;
    $('bigSave').download='ovital-'+img.alt.replace(/[^0-9a-z_-]/gi,'')+($('bigImage').src.startsWith('data:image/gif')?'.gif':'.png');
    $('bigQR').showModal();
  }
  $('bigQR').onclose=()=>{$('bigImage').removeAttribute('src');$('bigSave').removeAttribute('href');};
  const qrSelector='.qr-card img,.modal-qr-box img';
  document.addEventListener('click',e=>{if(e.target.matches(qrSelector))zoomQR(e.target);});
  document.addEventListener('keydown',e=>{
    if(e.target.matches(qrSelector)&&['Enter',' '].includes(e.key)){e.preventDefault();zoomQR(e.target);}
  });
  const enableZoom=()=>document.querySelectorAll(qrSelector).forEach(img=>{
    img.tabIndex=0;img.title='查看高清二维码并下载';img.setAttribute('role','button');
  });
  enableZoom();
  for(const target of ['cfQrGrid','qrPair'])new MutationObserver(enableZoom).observe($(target),{childList:true});
  $('clearKey').onclick=()=>{$('cfKey').value='';$('cfQrGrid').replaceChildren();};
  for(const key of ['cfKey','cfHost','cfFontSize'])$(key).addEventListener('input',()=>$('cfQrGrid').replaceChildren());
  $('batchPics').onclick=()=>{
    if(!selectedSources.size)return showToast('先在图源库中勾选图源');
    const items=new Set();
    for(const s of selectedSourceList()){
      for(const id of [s.overlay_id_1,s.overlay_id_2,s.map_id])if(source(id))items.add(source(id));
    }
    const parts=['<!doctype html><meta charset="utf-8"><title>'+esc(ovitalText('奥维二维码'))+'</title><p>'+esc(ovitalText('按顺序先扫叠加层，再扫底图'))+'</p>'];
    for(const s of [...items].sort((a,b)=>Number(b.is_overlay)-Number(a.is_overlay))){
      parts.push('<figure style="display:inline-block;width:250px;vertical-align:top"><img width="224" src="'+qrApiUrl(s.ovobj_qr)+'"><figcaption>'+s.map_id+' · '+esc(s.name)+'</figcaption></figure>');
    }
    downloadTextFile('ovital-qr.html',parts.join(''),'text/html;charset=utf-8');
  };

  function previewURL(url) {
    if(!/^https?:\/\//i.test(url))return '';
    return location.protocol==='https:' ? url.replace(/^http:/i,'https:') : url;
  }
  const mappable=s=>s && !quality(s.map_id)?.preview_blocked && [0,1].includes(s.projection_code);
  function tileURL(s,x,y,z) {
    const flip=2**z-y-1;
    let quad='';
    for(let b=z-1;b>=0;b--)quad+=String(((x>>b)&1)+2*((y>>b)&1));
    const values={x,y,z,'y!':flip,'x/16':Math.floor(x/16),'y!/16':Math.floor(flip/16),serverpart:s.serverpart[0]||'0'};
    const url=s.ovital_url.replaceAll('{$x}{$y}{$z}{4}',quad)
      .replace(/\{\$([^}]+)\}/g,(match,k)=>values[k]??match);
    const secure=url.replace(/^http:\/\/(webst01|webrd01)\.is\.autonavi\.com\//,'https://$1.is.autonavi.com/');
    return /[{}]/.test(secure)?'':previewURL(secure);
  }
  const pane=$('mapPane');
  let lng=116.4074,lat=39.9042,z=12,low=1,high=19,revision=0,drag=null;
  const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
  const world=()=>256*2**z;
  function center(){
    const w=world();
    return [(lng+180)/360*w,(1-Math.asinh(Math.tan(lat*Math.PI/180))/Math.PI)*w/2];
  }
  // Ephemeral comparison layer. Never add its URL to the library or recent items.
  let privateBase=null;
  function layer(key){
    if(privateBase && Number($(key).value)===privateBase.map_id)return privateBase;
    return source($(key).value);
  }
  function comparePrivate(base,xy){
    privateBase=base;
    [lng,lat]=xy;z=12;
    openMap(base.map_id);
  }
  function choose(key,rows,hint,preferred){
    const select=$(key);
    select.replaceChildren(...(hint?[new Option(hint,'')]:[]),...rows.map(s=>new Option(s.map_id+' · '+s.name,s.map_id)));
    if(rows.some(s=>s.map_id===preferred))select.value=String(preferred);
  }
  function compatible(a,b){
    const upper=s=>quality(s.map_id)?.preview_limit??s.max_zoom;
    return a.projection_code===b.projection_code && Math.max(a.min_zoom,b.min_zoom)<=Math.min(upper(a),upper(b));
  }
  let four=false;
  const fingers=new Map();
  let span=0;
  function setFour(on){
    four=on;
    pane.classList.toggle('quad',on);
    $('quad').textContent=on?'返回双图':'四图同屏';
    for(const key of ['baseC','baseD'])$(key).parentElement.hidden=!on;
    for(const key of ['road','split','opacity'])$(key).parentElement.hidden=on;
  }
  function syncExtras(){
    const chosen=[layer('baseA'),layer('baseB')].filter(Boolean);
    for(const key of ['baseC','baseD']){
      const list=SOURCES.filter(s=>mappable(s)&&!s.is_overlay&&!chosen.includes(s)&&chosen.every(x=>compatible(s,x)));
      choose(key,list,'',layer(key)?.map_id);
      if(layer(key))chosen.push(layer(key));
    }
    $('quad').disabled=chosen.length!==4;
    if(four&&chosen.length!==4)setFour(false);
    $('timeline').max=Math.max(1,$('dates').options.length-1);
    $('timeline').parentElement.hidden=$('dates').options.length<2;
    $('timeline').value=Math.max(1,$('dates').selectedIndex);
  }
  $('quad').onclick=()=>{setFour(!four);drawMap();};
  $('wide').onclick=()=>{
    $('wide').textContent=$('mapBox').classList.toggle('wide')?'还原窗口':'铺满屏幕';
    drawMap();
  };
  $('baseC').onchange=()=>{syncExtras();drawMap();};
  $('baseD').onchange=drawMap;
  $('timeline').oninput=()=>{
    $('dates').selectedIndex=Number($('timeline').value);
    $('dates').onchange();
  };
  function baseOptions(otherId){
    const a=layer('baseA');
    const bases=SOURCES.filter(s=>mappable(s)&&!s.is_overlay&&s!==a&&compatible(a,s));
    choose('baseB',bases,'不对比',otherId);
    const times=bases.filter(s=>s.category==='historical-imagery').sort((a,b)=>b.name.localeCompare(a.name));
    choose('dates',times,'按日期选图',otherId);
    roadOptions();
  }
  let currentRoadPlan;
  function roadOptions(){
    syncExtras();
    const a=layer('baseA'),b=layer('baseB');
    const overlays=SOURCES.filter(s=>(s.is_overlay||quality(s.map_id)?.heatmap)&&mappable(s)&&[a,b].filter(Boolean).every(x=>s!==x&&compatible(x,s)&&['global',x.region].includes(s.region)));
    currentRoadPlan=orderRoads(overlays,a);
    choose('road',overlays,'不叠加',layer('road')?.map_id);
  }
  function splitMap(){
    $('mapB').style.clipPath='none';
    $('divider').hidden=true;
    if(four)return;
    const pos=$('split').value+'%';
    $('mapB').style.background=layer('baseB')?'var(--surface-2)':'transparent';
    $('mapB').style.clipPath='inset(0 0 0 '+pos+')';
    $('divider').style.left=pos;
    $('divider').hidden=!layer('baseB');
    $('split').disabled=!layer('baseB');
    $('opacity').disabled=!layer('road');
    $('mapRoad').style.opacity=1-$('opacity').value/100;
  }
  function drawMap(){
    if(!$('mapBox').open)return;
    const items=[layer('baseA'),layer('baseB'),four?layer('baseC'):null,four?layer('baseD'):null,four?null:layer('road')];
    const active=items.filter(Boolean);
    low=Math.max(...active.map(s=>s.min_zoom));
    high=Math.min(...active.map(s=>quality(s.map_id)?.preview_limit??s.max_zoom));
    if(high<low){
      revision++;
      for(const el of pane.querySelectorAll('div'))el.replaceChildren();
      $('mapState').textContent='当前图层没有共同可预览层级，请切换图层。';return;
    }
    z=clamp(z,low,high);
    $('mbCredit').hidden=!active.includes(privateBase);
    $('mbFeedback').href='https://apps.mapbox.com/feedback/#/'+lng+'/'+lat+'/'+z;
    $('level').textContent='Z'+z;
    $('lon').value=lng.toFixed(5);$('lat').value=lat.toFixed(5);
    $('minus').disabled=z<=low;$('plus').disabled=z>=high;
    const width=pane.clientWidth/(four?2:1),height=pane.clientHeight/(four?2:1);
    const [cx,cy]=center(),left=cx-width/2,top=cy-height/2,n=2**z;
    const version=++revision;
    let total=0,ok=0,failed=0;
    const roadNote = !four && currentRoadPlan ? roadStatus(currentRoadPlan,items[4]?.map_id,false) : '';
    const status=()=> {
      $('mapState').textContent=(active.some(s=>quality(s.map_id)?.archive_warning)?'仅显示直接返回的历史瓦片 · ':'')+(active.some(s=>quality(s.map_id)?.heatmap)?'热力图上限 Z'+high+' · ':'')+items[0].projection+' · 已载入 '+ok+'/'+total+(failed?' · 未载入 '+failed+' 块，请检查图源覆盖或网络':'')+(roadNote?' · '+roadNote:'');
    };
    ['mapA','mapB','mapC','mapD','mapRoad'].forEach((key,i)=>{
      const box=$(key),s=items[i];
      box.hidden=!s;box.dataset.label=s?'ABCD'[i]+' · '+s.map_id:'';
      box.style.transform='';box.replaceChildren();
      if(!s)return;
      for(let x=Math.floor(left/256);x<Math.ceil((left+width)/256);x++){
        for(let y=Math.max(0,Math.floor(top/256));y<Math.min(n,Math.ceil((top+height)/256));y++){
          const url=s===privateBase?s.tile(((x%n)+n)%n,y,z):tileURL(s,((x%n)+n)%n,y,z);
          total++;
          if(!url){failed++;continue;}
          const img=new Image(256,256);
          img.alt='';img.referrerPolicy='no-referrer';img.draggable=false;
          img.style.left=Math.round(x*256-left)+'px';img.style.top=Math.round(y*256-top)+'px';
          img.onload=()=>{if(version===revision){ok++;status();}};
          img.onerror=()=>{if(version===revision){failed++;img.remove();status();}};
          if(quality(s.map_id)?.heatmap){img.style.width='256px';img.style.height='256px';}
          box.append(img);
          if(s===privateBase){
            img.style.width=img.style.height='256px';
            img.referrerPolicy='strict-origin';img.src=url;
          }else loadPreview(img,url,s.map_id);
        }
      }
    });
    splitMap();status();
  }
  function openMap(id){
    const all=SOURCES.filter(s=>mappable(s)&&!s.is_overlay);
    if(privateBase)all.unshift(privateBase);
    if(!all.length)return showToast('暂无可预览的墨卡托底图');
    const s=all.find(s=>s.map_id===id)||all.find(s=>s.map_id===215)||all[0];
    const profile=quality(s.map_id);
    if(id && profile?.focus){[lat,lng]=profile.center;z=profile.zoom;}
    choose('baseA',all,'',s.map_id);
    baseOptions(privateBase?215:undefined);
    if(!id&&$('baseB').options.length>1){
      const pair=[...$('baseB').options].find(o=>o.value==='216')||$('baseB').options[1];
      $('baseB').value=pair.value;roadOptions();
    }
    if(s!==privateBase)remember(s.map_id);
    $('mapBox').showModal();drawMap();
  }
  $('mapBox').onclose=()=>{
    privateBase=null;$('mbCredit').hidden=true;
    revision++;drag=null;fingers.clear();setFour(false);picking('');
    for(const el of pane.querySelectorAll('div'))el.replaceChildren();
  };
  $('baseA').onchange=()=>{if(layer('baseA')!==privateBase)remember(layer('baseA').map_id);baseOptions(layer('baseB')?.map_id);drawMap();};
  $('baseB').onchange=()=>{ $('dates').value=$('baseB').value; if(!$('dates').value)$('dates').value='';roadOptions();drawMap(); };
  $('dates').onchange=()=>{$('baseB').value=$('dates').value;roadOptions();drawMap();};
  $('road').onchange=drawMap;
  $('opacity').oninput=$('split').oninput=splitMap;
  $('locate').onclick=()=>{
    const x=$('lon').valueAsNumber,y=$('lat').valueAsNumber;
    if(!(Math.abs(x)<=180&&Math.abs(y)<=85.05113)){$('mapState').textContent='请检查经纬度范围';return;}
    lng=x;lat=y;drawMap();
  };
  function zoom(delta){
    const next=clamp(z+delta,low,high);
    if(next!==z){z=next;drawMap();}
  }
  $('minus').onclick=()=>zoom(-1);$('plus').onclick=()=>zoom(1);
  let timer;
  pane.onwheel=e=>{e.preventDefault();clearTimeout(timer);timer=setTimeout(()=>zoom(e.deltaY<0?1:-1),125);};
  pane.onpointerdown=e=>{
    fingers.set(e.pointerId,[e.clientX,e.clientY]);
    if(fingers.size>1){
      drag=null;span=0;pane.setPointerCapture(e.pointerId);return;
    }
    pane.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,e.pointerId];
  };
  pane.onpointermove=e=>{
    if(fingers.has(e.pointerId))fingers.set(e.pointerId,[e.clientX,e.clientY]);
    if(fingers.size===2){
      const [a,b]=fingers.values(),dist=Math.hypot(a[0]-b[0],a[1]-b[1]);
      if(!span)span=dist;
      if(dist>span*1.4||dist<span/1.4){zoom(dist>span?1:-1);span=dist;}
      return;
    }
    if(!drag||drag[2]!==e.pointerId)return;
    for(const el of pane.querySelectorAll('div'))el.style.transform='translate('+(e.clientX-drag[0])+'px,'+(e.clientY-drag[1])+'px)';
  };
  pane.onpointerup=e=>{
    fingers.delete(e.pointerId);
    if(!drag||drag[2]!==e.pointerId)return;
    if(pickMode&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<=5){
      drag=null;pickAt(e);return;
    }
    const [cx,cy]=center(),w=world();
    lng=(((cx-e.clientX+drag[0])/w%1)+1)%1*360-180;
    lat=Math.atan(Math.sinh(Math.PI*(1-2*clamp((cy-e.clientY+drag[1])/w,0,1))))*180/Math.PI;
    drag=null;drawMap();
  };
  pane.onpointercancel=()=>{fingers.clear();drag=null;drawMap();};
  addEventListener('resize',()=>{if($('mapBox').open){clearTimeout(timer);timer=setTimeout(drawMap,160);}});

  // Time actual image loads. Successful decodes do not establish geographic coverage.
  function sample(url,id){
    return new Promise(resolve=>{
      const img=new Image();
      img.referrerPolicy='no-referrer';
      const start=performance.now();
      const stop=setTimeout(()=>{finish(null);img.removeAttribute('src');},5000);
      function finish(ms){clearTimeout(stop);img.onload=img.onerror=null;resolve(ms);}
      img.onload=()=>finish(img.naturalWidth>=128&&img.naturalHeight>=128?Math.round(performance.now()-start):null);
      img.onerror=()=>finish(null);
      loadPreview(img,url,id);
    });
  }
  function neighbor(s,r,i){
    const n=2**r.zoom;
    const x=Math.floor((r.center[1]+180)/360*n);
    const y=Math.floor((1-Math.asinh(Math.tan(r.center[0]*Math.PI/180))/Math.PI)*n/2);
    return tileURL(s,(x+n+(i===1?1:-1))%n,y,r.zoom);
  }
  async function runTest(){
    const chosen=selectedSourceList();
    const targets=(chosen.length?chosen:featuredSources()).filter(s=>quality(s.map_id)?.preview).slice(0,6);
    if(!targets.length)return showToast('请先勾选有预览样本的图源');
    $('bench').disabled=$('benchPick').disabled=true;
    const msg=$('atlasResult');
    msg.textContent='本机测速中…';
    msg.scrollIntoView({block:'center'});
    const reports=[];
    local.clear();
    try{
      await Promise.all(targets.map(async s=>{
        const r=quality(s.map_id),url=previewURL(r.preview);
        const values=[];
        for(let i=0;i<3;i++){
          const target=i && mappable(s) && r.center ? neighbor(s,r,i) : url;
          const value=target?await sample(target,s.map_id):null;
          if(value!==null)values.push(value);
        }
        values.sort((a,b)=>a-b);
        if(values.length===2)local.set(s.map_id,Math.round((values[0]+values[1])/2));
        if(values.length===3)local.set(s.map_id,values[1]);
        reports.push(s.name+' '+values.length+'/3'+(local.has(s.map_id)?' · '+local.get(s.map_id)+' ms':' · 样本不足'));
      }));
      const best=[...local].sort((a,b)=>a[1]-b[1])[0];
      msg.replaceChildren(node('strong',best?'本轮最快 · '+source(best[0]).name+'（'+best[1]+' ms）':'无足够的成功样本，请检查浏览器及网络'));
      reports.forEach(t=>msg.append(node('div',t)));
      render();
    }finally{$('bench').disabled=$('benchPick').disabled=false;}
  }
  $('bench').onclick=$('benchPick').onclick=runTest;
  $('results').onclick=()=>{
    if(!local.size)return showToast('请先完成本机测速');
    resetFilters(true);$('speed').value='local';$('sortFilter').value='device';jumpToCatalog();
  };
  groups();
  if(![...new URLSearchParams(location.search).keys()].some(key=>key!=='lang')){
    fields.forEach(key=>{if([...$(key).options].some(o=>o.value===state[key]))$(key).value=state[key];});
    if(typeof state.query==='string')syncQuery(state.query);
    if(!local.size && $('speed').value==='local')$('speed').value='';
    if(!local.size && $('sortFilter').value==='device')$('sortFilter').value='default';
    if([...document.querySelectorAll('#quickTabs button')].some(b=>b.dataset.preset===state.preset))setPreset(state.preset);
  }
  let pickMode='';
  function picking(mode){
    pickMode=mode;
    $('satPickMode').setAttribute('aria-pressed',String(!!mode));
    $('satPickMode').textContent=mode?'点击地图取点 · 取消':'取点查日期';
  }
  function pickAt(e){
    if(layer('baseA')?.projection_code!==0){
      showToast('请切换到 WGS84 墨卡托底图取点');return;
    }
    const rect=pane.getBoundingClientRect(),w=world(),[x,y]=center();
    const width=pane.clientWidth/(four?2:1),height=pane.clientHeight/(four?2:1);
    const px=x+((e.clientX-rect.left-pane.clientLeft+pane.clientWidth)%width)-width/2;
    const py=y+((e.clientY-rect.top-pane.clientTop+pane.clientHeight)%height)-height/2;
    const xy=[(((px/w)%1+1)%1)*360-180,Math.atan(Math.sinh(Math.PI*(1-2*clamp(py/w,0,1))))*180/Math.PI];
    const mode=pickMode;
    picking('');$('mapBox').close();
    querySatellite(mode,xy.map(n=>Number(n.toFixed(6))),[layer('baseA'),layer('baseB')].filter(Boolean).map(s=>s.map_id));
  }
  $('satPickMode').onclick=()=>picking(pickMode?'':'esri');
  const querySatellite=mountSatellite(satelliteIndex,{
    preview:openMap,
    pick(mode,xy,a,b){
      openMap(mode==='esri'&&a?a:215);
      [lng,lat]=xy;
      if(mode==='esri')baseOptions(b);
      drawMap();picking(mode);
    },
    compare(a,b,xy){
      openMap(a);[lng,lat]=xy;z=17;
      baseOptions(b);$('split').value=50;drawMap();
    }
  });
  return {comparePrivate,draw,sort,accept,reset,remember,mappable,isStar:id=>stars.has(id)};
})();
render();
