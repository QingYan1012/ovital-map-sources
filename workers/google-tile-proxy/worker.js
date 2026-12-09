/**
 * Cloudflare Workers — Multi-Imagery & Road Tile Proxy for OvitalMap (奥维互动地图)
 *
 * Security & Performance:
 *  - Mandatory fail-closed `ACCESS_KEY` secret (`?k=YOUR_KEY`): returns 503 if unset, 403 if wrong.
 *  - Strict allowlist supporting multi-imagery sources & adjustable road font sizes:
 *      /vt   : Google Maps mt0..3 (lyrs in s/y/h/m/p/t/r, scale in 1/2/4 for road font size, auto-failover to khms on 5xx)
 *      /kh   : Google Earth khms0..3 high-res imagery
 *      /bing : Bing dynamic/ecn satellite & hybrid tiles (`?q=<quadkey>&it=A|A,G,L|G,L`)
 *      /esri : Esri World Imagery / Clarity / Transportation (`?layer=imagery|clarity|transport&z=&y=&x=`)
 *  - Deterministic shard balancing + Cloudflare Edge Cache (7 days).
 */

const ALLOWED_LYRS = new Set(["s", "y", "h", "m", "p", "t", "r"]);
const ALLOWED_SCALES = new Set(["1", "2", "4"]);
const ALLOWED_BING_IT = new Set(["A", "A,G,L", "G,L", "G"]);
const ESRI_LAYERS = {
  imagery: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile",
  clarity: "https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile",
  transport: "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile",
  labels: "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile",
};
const DEFAULT_KH_VERSION = "1017";
const EDGE_CACHE_TTL_SECONDS = 60 * 60 * 24 * 7; // 7 days

const UPSTREAM_HEADERS = {
  "User-Agent":
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  Accept: "image/avif,image/webp,image/png,image/jpeg,image/*,*/*;q=0.8",
};

function jsonResponse(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    },
  });
}

function isValidCoord(val) {
  return typeof val === "string" && /^\d{1,8}$/.test(val);
}

async function fetchUpstream(targetUrl) {
  return fetch(targetUrl, {
    headers: UPSTREAM_HEADERS,
    cf: { cacheEverything: true, cacheTtl: EDGE_CACHE_TTL_SECONDS },
  });
}

export default {
  async fetch(request, env, ctx) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    const url = new URL(request.url);
    if (url.pathname === "/health" || url.pathname === "/") {
      return jsonResponse({
        ok: true,
        service: "ovital-google-tile-proxy",
        routes: ["/vt", "/kh", "/bing", "/esri"],
        font_scales: ["1", "2", "4"],
      });
    }

    // Fail-closed mandatory access key check
    if (!env || !env.ACCESS_KEY || !String(env.ACCESS_KEY).trim()) {
      return jsonResponse(
        { ok: false, error: "ACCESS_KEY secret is not configured on this Worker" },
        503
      );
    }
    if ((url.searchParams.get("k") || "") !== env.ACCESS_KEY) {
      return new Response("Forbidden: invalid access key", { status: 403 });
    }

    let upstreamUrl = "";
    let fallbackUrl = "";

    if (url.pathname === "/vt") {
      const lyrsRaw = url.searchParams.get("lyrs") || "";
      const lyrsBase = lyrsRaw.split("@", 1)[0];
      const x = url.searchParams.get("x");
      const y = url.searchParams.get("y");
      const z = url.searchParams.get("z");
      if (!ALLOWED_LYRS.has(lyrsBase) || !isValidCoord(x) || !isValidCoord(y) || !isValidCoord(z)) {
        return new Response("Bad Request: invalid tile parameters", { status: 400 });
      }
      const shard = (Number(x) + Number(y)) & 3;
      const forwardParams = new URLSearchParams({ lyrs: lyrsRaw, x, y, z });
      const hl = url.searchParams.get("hl");
      if (hl && /^[a-zA-Z-]{2,10}$/.test(hl)) forwardParams.set("hl", hl);
      const gl = url.searchParams.get("gl");
      if (gl && /^[a-zA-Z]{2}$/.test(gl)) forwardParams.set("gl", gl);
      const scale = url.searchParams.get("scale");
      if (scale && ALLOWED_SCALES.has(scale)) forwardParams.set("scale", scale);
      upstreamUrl = `https://mt${shard}.google.com/vt?${forwardParams.toString()}`;
      if (lyrsBase === "s" && !gl) {
        fallbackUrl = `https://khms${shard}.google.com/kh/v=${DEFAULT_KH_VERSION}&x=${x}&y=${y}&z=${z}`;
      }
    } else if (url.pathname === "/kh") {
      const x = url.searchParams.get("x");
      const y = url.searchParams.get("y");
      const z = url.searchParams.get("z");
      const v = url.searchParams.get("v") || DEFAULT_KH_VERSION;
      if (!isValidCoord(x) || !isValidCoord(y) || !isValidCoord(z) || !/^\d{1,5}$/.test(v)) {
        return new Response("Bad Request: invalid kh tile parameters", { status: 400 });
      }
      const shard = (Number(x) + Number(y)) & 3;
      upstreamUrl = `https://khms${shard}.google.com/kh/v=${v}&x=${x}&y=${y}&z=${z}`;
    } else if (url.pathname === "/bing") {
      const q = url.searchParams.get("q") || "";
      const it = url.searchParams.get("it") || "A";
      if (!/^[0-3]{1,22}$/.test(q) || !ALLOWED_BING_IT.has(it)) {
        return new Response("Bad Request: invalid bing tile parameters", { status: 400 });
      }
      const shard = Number(q[q.length - 1]) & 3;
      upstreamUrl = `https://t${shard}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/${q}?mkt=zh-CN&it=${it}&n=z`;
    } else if (url.pathname === "/esri") {
      const layer = url.searchParams.get("layer") || "imagery";
      const x = url.searchParams.get("x");
      const y = url.searchParams.get("y");
      const z = url.searchParams.get("z");
      const base = ESRI_LAYERS[layer];
      if (!base || !isValidCoord(x) || !isValidCoord(y) || !isValidCoord(z)) {
        return new Response("Bad Request: invalid esri tile parameters", { status: 400 });
      }
      upstreamUrl = `${base}/${z}/${y}/${x}`;
    } else {
      return new Response("Forbidden: path not allowed", { status: 403 });
    }

    const cacheKey = new Request(upstreamUrl, { method: "GET" });
    const cache = caches.default;
    let response = await cache.match(cacheKey);
    if (response) return response;

    let upstreamResp = await fetchUpstream(upstreamUrl);
    if (!upstreamResp.ok && fallbackUrl && upstreamResp.status >= 500) {
      upstreamResp = await fetchUpstream(fallbackUrl);
    }
    if (!upstreamResp.ok) {
      return new Response(upstreamResp.body, {
        status: upstreamResp.status,
        headers: { "cache-control": "no-store" },
      });
    }

    const headers = new Headers(upstreamResp.headers);
    headers.set("cache-control", `public, max-age=${EDGE_CACHE_TTL_SECONDS}`);
    headers.set("access-control-allow-origin", "*");
    headers.delete("set-cookie");

    response = new Response(upstreamResp.body, { status: 200, headers });
    ctx.waitUntil(cache.put(cacheKey, response.clone()));
    return response;
  },
};
