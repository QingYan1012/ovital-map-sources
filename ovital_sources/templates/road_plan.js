// Only validated road IDs may become automatic bindings. Other overlays stay selectable.
function orderRoads(rows, base) {
  const route = document.getElementById('routeFilter').value;
  const p = ROAD_PLAN;
  let roads = [], manual = [], preferred = 0;
  if (base.projection_code === 0) {
    const bing = base.map_id === 219;
    roads = bing ? p.bing : p.global;
    preferred = bing ? 350 : 346;
    if (route === 'china-direct') {
      roads = roads.filter(id => SOURCE_BY_ID[id]?.network_route === route);
      preferred = 350;
    }
    manual = [...p.labels, ...p.night];
  } else if (base.projection_code === 1 && base.region === 'china') {
    const tencent = base.map_id === 203;
    preferred = route === 'overseas' ? 345 : tencent ? 344 : 331;
    roads = [...(route === 'overseas' ? p.china_google : []),
             ...(tencent ? p.tencent : p.china), ...p.plain];
  }
  const ids = [...new Set([...roads, ...manual])];
  const rank = row => ids.includes(row.map_id) ? ids.indexOf(row.map_id) : ids.length;
  rows.sort((a,b) => rank(a) - rank(b));
  const available = roads.filter(id => rows.some(row => row.map_id === id));
  const bound = base.overlay_id_2 || base.overlay_id_1 || 0;
  if (!route && bound) preferred = bound;
  const first = !route && available.includes(bound) ? bound : available[0] || 0;
  return {available, first, preferred, selected: bound ? first : 0};
}

function roadStatus(plan, selected, automatic) {
  const {first, preferred, available} = plan;
  if (!available.length) return selected ? '暂无可用路网 · 手动选择图层 '+selected : '暂无可用路网';
  const chosen = selected || first;
  const others = available.filter(id => id !== chosen);
  const title = !selected ? '推荐路网' : !automatic ? '手动选择图层' :
    first !== preferred ? '已自动替补' : '当前路网';
  return title+' '+chosen+' · '+(others.length ? '可用备用路网 '+others.join(' / ') : '暂无备用路网');
}

function qrRoads(base) {
  const rows = ROAD_OVERLAYS.filter(o => o.projection_code === base.projection_code &&
    o.map_id !== base.map_id && ['global',base.region].includes(o.region) &&
    Math.max(o.min_zoom,base.min_zoom)<=Math.min(o.max_zoom,base.max_zoom));
  return {rows, ...orderRoads(rows, base)};
}
