/* sw.js — Service worker de "Mis Agentes".
   Solo cachea la cáscara de la app (HTML, manifiesto e iconos) para que
   abra sin conexión. Las llamadas a los agentes (Ollama / OpenClaw /
   Hermes) siempre van a la red y nunca se cachean. */

const CACHE = "mis-agentes-v1";
const SHELL = ["./index.html", "./manifest.json", "./icon-180.png", "./icon-192.png", "./icon-512.png"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  // Nunca cachear llamadas a APIs de agentes.
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/v1/")) return;
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches.match(event.request).then(
      (cached) => cached || fetch(event.request).then((resp) => {
        const copy = resp.clone();
        caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        return resp;
      })
    )
  );
});
