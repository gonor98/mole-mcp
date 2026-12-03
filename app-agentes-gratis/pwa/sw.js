/* sw.js — Service worker de "Mis Agentes".
   Solo cachea la cáscara de la app (HTML, manifiesto e iconos) para que
   abra sin conexión. Las llamadas a los agentes (Ollama / OpenClaw /
   Hermes) siempre van a la red y nunca se cachean.
   v2 (3-dic-2026): si falta un archivo de la cáscara, el service worker se
   instala igual (antes cache.addAll fallaba entero porque los iconos no
   existían) y ya no guarda respuestas de error en la caché. */

const CACHE = "mis-agentes-v2";
const SHELL = ["./index.html", "./manifest.json", "./icon-180.png", "./icon-192.png", "./icon-512.png"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => Promise.all(SHELL.map((url) => cache.add(url).catch(() => null))))
      .then(() => self.skipWaiting())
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
  if (event.request.method !== "GET") return;
  // Solo la cáscara de este mismo origen; nunca las APIs de los agentes.
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/v1/")) return;
  event.respondWith(
    caches.match(event.request).then(
      (cached) => cached || fetch(event.request).then((resp) => {
        if (resp.ok && resp.type === "basic") {
          const copy = resp.clone();
          caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        }
        return resp;
      })
    )
  );
});
