// Caches the app shell so the site opens fast and works offline.
// Videos are not cached here (they stream from the server).
const CACHE = 'mm-shell-v7';
const SHELL = ['./', 'index.html', 'css/style.css', 'js/sound.js', 'js/util.js', 'js/data.js', 'js/scene.js', 'js/games.js', 'js/part1.js', 'js/core.js',
  'manifest.webmanifest', 'img/icon.svg', 'img/icon-192.png', 'img/icon-512.png',
  // part 2: כיתה ד' ספר 10 חלק 2
  'g4-b10-p2/', 'g4-b10-p2/index.html', 'g4-b10-p2/css/part2.css', 'g4-b10-p2/js/data.js', 'g4-b10-p2/js/part2.js', 'g4-b10-p2/manifest.webmanifest'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || url.pathname.endsWith('.mp4')) return;
  // network first, fall back to cache (so updates show up right away)
  e.respondWith(fetch(e.request).then(r => {
    const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); return r;
  }).catch(() => caches.match(e.request)));
});
