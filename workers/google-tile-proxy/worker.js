/**
 * Cloudflare Workers — Google Satellite & Road Tile Proxy for OvitalMap (奥维互动地图)
 *
 * Security & Performance:
 *  - Strict allowlist: ONLY proxies Google Maps `/vt` (lyrs in s/y/h/m/p/t) & `/kh` tile paths.
 *    All other paths return 403 so this Worker can NEVER be abused as an open proxy.
 *  - Optional `ACCESS_KEY` environment secret (`?k=YOUR_KEY`) to protect your 100k/day free quota.
 *  - Deterministic shard balancing across `mt0..mt3.google.com` + Cloudflare Edge Cache (7 days).
 */

const ALLOWED_LYRS = new Set(["s", "y", "h", "m", "p", "t", "r"]);
const EDGE_CACHE_TTL_SECONDS = 60 * 60 * 24 * 7; // 7 days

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

export default {
  async fetch(request, env, ctx) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    const url = new URL(request.url);

    // Health check endpoint (does not require key)
    if (url.pathname === "/health" || url.pathname === "/") {
      return jsonResponse({ ok: true, service: "ovital-google-tile-proxy" });
    }

    // Mandatory access key protection (fail-closed: never run as an open public relay)
    // Configure `ACCESS_KEY` in Cloudflare Worker Settings -> Variables and Secrets (type: Secret).
    if (!env || !env.ACCESS_KEY || !String(env.ACCESS_KEY).trim()) {
      return jsonResponse(
        { ok: false, error: "ACCESS_KEY secret is not configured on this Worker" },
        503
      );
    }
    const provided = url.searchParams.get("k") || "";
    if (provided !== env.ACCESS_KEY) {
      return new Response("Forbidden: invalid access key", { status: 403 });
    }

    // Strict tile path validation
    let upstreamUrl = "";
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
      const forwardParams = new URLSearchParams();
      forwardParams.set("lyrs", lyrsRaw);
      forwardParams.set("x", x);
      forwardParams.set("y", y);
      forwardParams.set("z", z);
      const hl = url.searchParams.get("hl");
      if (hl && /^[a-zA-Z-]{2,10}$/.test(hl)) forwardParams.set("hl", hl);
      const gl = url.searchParams.get("gl");
      if (gl && /^[a-zA-Z]{2}$/.test(gl)) forwardParams.set("gl", gl);
      upstreamUrl = `https://mt${shard}.google.com/vt?${forwardParams.toString()}`;
    } else if (url.pathname === "/kh") {
      const x = url.searchParams.get("x");
      const y = url.searchParams.get("y");
      const z = url.searchParams.get("z");
      const v = url.searchParams.get("v") || "1017";
      if (!isValidCoord(x) || !isValidCoord(y) || !isValidCoord(z) || !/^\d{1,5}$/.test(v)) {
        return new Response("Bad Request: invalid kh tile parameters", { status: 400 });
      }
      const shard = (Number(x) + Number(y)) & 3;
      upstreamUrl = `https://khms${shard}.google.com/kh/v=${v}&x=${x}&y=${y}&z=${z}`;
    } else {
      return new Response("Forbidden: path not allowed", { status: 403 });
    }

    // Normalize cache key (strip access key `k` so edge cache stays clean & shared)
    const cacheUrl = new URL(upstreamUrl);
    const cacheKey = new Request(cacheUrl.toString(), { method: "GET" });
    const cache = caches.default;

    let response = await cache.match(cacheKey);
    if (response) {
      return response;
    }

    const upstreamResp = await fetch(upstreamUrl, {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        Accept: "image/avif,image/webp,image/png,image/jpeg,image/*,*/*;q=0.8",
      },
      cf: {
        cacheEverything: true,
        cacheTtl: EDGE_CACHE_TTL_SECONDS,
      },
    });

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

    response = new Response(upstreamResp.body, {
      status: 200,
      headers,
    });
    ctx.waitUntil(cache.put(cacheKey, response.clone()));
    return response;
  },
};
