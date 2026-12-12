// Bộ nhớ đệm để app chạy được khi không có mạng. Đổi VERSION khi cập nhật dữ liệu lớn.
const VERSION = 'teid-v77';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'data/vdd-thuc-pham.json', 'data/vdd-mon-an.json',
  'data/thuc-pham-bo-sung.json', 'data/ghep-thanh-phan.json', 'data/vdd-mon-chin.json', 'data/vdd-quy-doi-chin.json', 'data/thuc-pham-song.json', 'data/thu-vien-nhom.json', 'data/bai-tap.json', 'icons/icon-192.png', 'icons/icon-512.png',
  'icons/lua/c0.webp', 'icons/lua/c1.webp', 'icons/lua/c2.webp', 'icons/lua/c3.webp', 'icons/lua/c4.webp', 'icons/lua/c5.webp', 'icons/lua/c6.webp',
  'icons/lua/s1.webp', 'icons/lua/s2.webp', 'icons/lua/s3.webp', 'icons/lua/s4.webp', 'icons/lua/s5.webp', 'icons/lua/s6.webp'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL.map(u => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
// Lấy bản mới khi có mạng, dùng bản đã lưu khi mất mạng.
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  // cache:'no-cache' buộc hỏi lại máy chủ (bỏ qua bộ đệm HTTP 10 phút của GitHub Pages).
  e.respondWith(fetch(req, { cache: 'no-cache' }).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req).then(r => r || caches.match('index.html'))));
});
