/* Deja el juego guardado en el teléfono: abre más rápido y funciona sin internet.
   Página y código: primero internet, para que los cambios lleguen solos. Fotos y cuerpos (llevan ?v=): primero lo guardado. */
const CAJA = 'zombi-1', letras = u => /^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
const mio = u => u.origin === location.origin || letras(u), fijo = u => letras(u) || u.searchParams.has('v');
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => { for (const n of await caches.keys()) if (n.startsWith('zombi-') && n !== CAJA) await caches.delete(n); await self.clients.claim(); })()));
async function guarda(p, r) {
  if (!r.ok && r.type !== 'opaque') return; const c = await caches.open(CAJA), u = new URL(p.url || p, location.href); await c.put(p, r);
  const v = u.searchParams.get('v'); if (v) for (const k of await c.keys()) { const w = new URL(k.url).searchParams.get('v'); if (w && w !== v) await c.delete(k); }   // fuera las fotos de versiones viejas
}
self.addEventListener('fetch', e => {
  const p = e.request, u = new URL(p.url); if (p.method !== 'GET' || !mio(u)) return;
  e.respondWith((async () => {
    if (fijo(u)) { const g = await caches.match(p); if (g) return g; }
    try { const r = await fetch(p), copia = r.clone(); e.waitUntil(guarda(p, copia).catch(() => { })); return r; }
    catch (x) { const g = await caches.match(p, { ignoreSearch: p.mode === 'navigate' }) || (p.mode === 'navigate' && await caches.match('/')); if (g) return g; throw x; }
  })());
});
self.addEventListener('message', e => {
  if (!e.data || !Array.isArray(e.data.guarda)) return;
  e.waitUntil((async () => { for (const n of ['/', ...e.data.guarda]) { const u = new URL(n, location.href); if (!mio(u) || u.pathname === '/sw.js' || await caches.match(u.href)) continue; try { const p = new Request(u.href, letras(u) && u.hostname.includes('googleapis') ? { mode: 'no-cors' } : {}); await guarda(p, await fetch(p)); } catch (x) { } } })());
});
