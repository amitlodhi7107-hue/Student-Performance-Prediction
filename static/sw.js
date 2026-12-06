const CACHE = "student-ai-v1";
self.addEventListener("install", event => event.waitUntil(caches.open(CACHE)));
self.addEventListener("fetch", event => {
  if (event.request.method === "GET" && new URL(event.request.url).origin === self.location.origin) {
    event.respondWith(fetch(event.request).catch(() => caches.match(event.request)));
  }
});
