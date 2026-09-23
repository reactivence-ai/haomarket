/* Public static shell only. Never cache HTML responses, API, cart, profile or orders. */
const CACHE = 'hao-public-v3';
const PUBLIC = ['/offline.html','/assets/icon.svg','/assets/icon-192.png','/assets/icon-512.png','/assets/photo-pending.svg','/assets/marketplace.css','/assets/original/app.css','/assets/original/app.js','/assets/cart-session-fix.js','/assets/pwa.js'];
self.addEventListener('install', event => event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(PUBLIC))));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('hao-public-') && key !== CACHE).map(key => caches.delete(key))))));
self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (request.mode === 'navigate') {
    event.respondWith(fetch(request).catch(() => caches.match('/offline.html')));
    return;
  }
  if (url.search || !PUBLIC.includes(url.pathname)) return;
  event.respondWith(caches.open(CACHE).then(async cache => {
    try {
      const response = await fetch(request);
      if (response.ok && response.type === 'basic' && !response.redirected && !/(no-store|private)/i.test(response.headers.get('Cache-Control') || '')) await cache.put(request,response.clone());
      return response;
    } catch (error) {
      const cached = await cache.match(request);
      if (cached) return cached;
      throw error;
    }
  }));
});
