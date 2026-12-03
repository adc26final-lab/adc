/* ADC OSCE 앱(설치형 웹앱)용 서비스 워커
   - 항상 인터넷에서 최신 파일을 먼저 받는다 (GitHub에 올린 수정이 바로 보이도록)
   - 인터넷이 안 될 때만 마지막으로 받아 둔 파일을 쓴다
   - 다른 사이트(Apps Script 원본 · Claude · ElevenLabs 등) 요청은 건드리지 않는다 */
const CACHE = "adc-osce-v1";
const CORE = ["./blocks.html", "./canberra_lounge.jpg", "./icon-192.png", "./icon-512.png", "./manifest.webmanifest"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if(req.method !== "GET") return;
  const url = new URL(req.url);
  if(url.origin !== self.location.origin) return;
  e.respondWith(
    fetch(req).then(res => {
      if(res && res.ok){ const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)).catch(() => {}); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match("./blocks.html")))
  );
});
