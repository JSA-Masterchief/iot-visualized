// IoT Visualized service worker: the site works offline after a visit, and a release replaces the old files cleanly.
//
// VERSION below is stamped by tools/stamp_sw.py at build time (a hash of the app shell), so every release gives browsers a new sw.js.
// What is cached, and how:
//   iotv-core-<VERSION>  the app shell listed in precache.json (scripts, styles, vendor libs, the parts/projects indexes, the Builder page).
//                        Deleted when a new version activates. Served network-first, so a release is picked up on the next load,
//                        never one load late (the page asks the server to revalidate, so the browser's 10 minute HTTP cache cannot serve old code).
//   iotv-pages           every page you open (network-first, the saved copy is used offline)
//   iotv-big             the in-browser compiler (avrc/*: wasm, libraries): cache-first, entries replaced when their hash in precache.json changes
//   iotv-run             models, thumbnails, firmware, data files and the CDN files (three.js, fonts) you used: stale-while-revalidate
const VERSION = '183caa2a6c';
const ROOT = new URL('./', self.registration.scope).href;
const CORE = 'iotv-core-' + VERSION, PAGES = 'iotv-pages', BIG = 'iotv-big', RUN = 'iotv-run';
const KEEP = [CORE, PAGES, BIG, RUN];
const CDN = /^https:\/\/(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
// visitor statistics (GoatCounter, only when the owner has switched it on in tools/build_site.py ANALYTICS): never cached, never answered by the worker
const ANALYTICS = /^https:\/\/(gc\.zgo\.at|[a-z0-9-]+\.goatcounter\.com)\//;
const rel = url => (url.startsWith(ROOT) ? url.slice(ROOT.length).split(/[?#]/)[0] : null);
const manifest = async () => (await fetch(ROOT + 'precache.json', { cache: 'no-store' })).json();

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    let core = [];
    try { core = (await manifest()).core || []; } catch { /* no manifest (dev server): nothing to precache */ }
    const c = await caches.open(CORE);
    const res = await Promise.allSettled(core.map(u => c.add(new Request(ROOT + u, { cache: 'reload' }))));
    const bad = res.filter(r => r.status === 'rejected').length;
    if (bad) console.warn(`[sw] ${bad} of ${core.length} shell files could not be cached`);
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (!KEEP.includes(k) && k.startsWith('iotv')) await caches.delete(k);
    // compiler files whose hash changed in this release are dropped, so the next compile fetches the new ones
    try {
      const m = (await manifest()).big || {}, big = await caches.open(BIG), metaKey = ROOT + '__big-meta';
      const old = await big.match(metaKey).then(r => (r ? r.json() : {}));
      for (const req of await big.keys()) { const p = rel(req.url); if (p && old[p] && m[p] && old[p] !== m[p].h) await big.delete(req); }
      await big.put(metaKey, new Response(JSON.stringify(Object.fromEntries(Object.entries(m).map(([k, v]) => [k, v.h]))), { headers: { 'content-type': 'application/json' } }));
    } catch { /* offline during activation: keep what is there */ }
    await self.clients.claim();
  })());
});

async function trim(cache, max) { const ks = await cache.keys(); for (let i = 0; i < ks.length - max; i++) await cache.delete(ks[i]); }
async function put(name, req, res, max) { try { const c = await caches.open(name); await c.put(req, res); if (max) trim(c, max); } catch { /* quota */ } }

// network first: always ask the server to revalidate (no-cache); fall back to the saved copy when offline or slow
async function networkFirst(req, name, { ms = 5000, max = 0, search = false, fresh = true } = {}) {
  const net = fetch(fresh ? new Request(req, { cache: 'no-cache' }) : req).then(res => { if (res.ok) put(name, req, res.clone(), max); return res; });
  net.catch(() => { });
  try { return await Promise.race([net, new Promise((_, rej) => setTimeout(rej, ms))]); }
  catch {
    const hit = await caches.match(req, { ignoreSearch: search });
    return hit || net;
  }
}
async function cacheFirst(req, name) {
  const hit = await caches.match(req); if (hit) return hit;
  const res = await fetch(req); if (res.ok) put(name, req, res.clone()); return res;
}
async function swr(req, name) {
  const hit = await caches.match(req);
  const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') put(name, req, res.clone()); return res; });
  if (hit) { net.catch(() => { }); return hit; }
  return net;
}
const OFFLINE = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Offline</title><body style="font:16px/1.5 system-ui;background:#09090b;color:#ddd;max-width:34rem;margin:12vh auto;padding:0 1.2rem"><h1 style="font-weight:500">You are offline</h1><p>This page was not saved on this device. Pages you have opened, the Circuit Builder and any projects you downloaded work without a connection.</p><p><a style="color:#d9b25f" href="./">Home</a> &middot; <a style="color:#d9b25f" href="build/">Circuit Builder</a></p>';

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  const url = req.url;
  if (ANALYTICS.test(url)) return;                                                      // straight to the network, nothing stored
  if (req.mode === 'navigate') {
    e.respondWith(networkFirst(req, PAGES, { max: 400, search: true }).catch(() => new Response(OFFLINE, { status: 503, headers: { 'content-type': 'text/html; charset=utf-8' } })));
    return;
  }
  const p = rel(url);
  if (p === null) { if (CDN.test(url)) e.respondWith(swr(req, RUN)); return; }
  if (p === 'sw.js' || p === 'precache.json') return;                                   // always from the network
  if (p.startsWith('avrc/')) e.respondWith(cacheFirst(req, BIG));
  else if (/^components\/[^/]+\/(model\.glb|thumb\.webp)$/.test(p) || /\.(png|webp|jpg|svg)$/.test(p) && !p.startsWith('assets/')) e.respondWith(swr(req, RUN));
  else e.respondWith((async () => {
    const inCore = await (await caches.open(CORE)).match(req);
    return networkFirst(req, inCore ? CORE : RUN, { search: false });
  })());
});

self.addEventListener('message', e => {
  if (e.data && e.data.type === 'hello' && e.source) e.source.postMessage({ type: 'hello', version: VERSION });
});
