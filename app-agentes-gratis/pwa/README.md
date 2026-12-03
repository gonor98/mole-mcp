# PWA "Mis Agentes" — cómo servirla e instalarla

App de chat en español, sin dependencias externas y sin claves guardadas en el código. Habla con el endpoint que configures en Ajustes (Ollama o un API compatible con OpenAI, como el gateway de OpenClaw o el API Server de Hermes). El historial se guarda solo en tu iPhone (localStorage).

## Archivos

- `index.html` — la app completa (interfaz + lógica).
- `manifest.json` — nombre, colores e iconos para instalarla.
- `sw.js` — service worker: cachea la cáscara para abrir sin conexión. Nunca cachea las llamadas a los agentes.
- `icon-180.png` / `icon-192.png` / `icon-512.png` — iconos (agregados el 3-dic-2026: faltaban y por eso el service worker no se instalaba).

## Servirla en el ThinkPad

La app es solo archivos estáticos. Para probarla en tu Wi-Fi:

```powershell
cd C:\ruta\a\pwa
python -m http.server 8080
```

Y en el iPhone (misma Wi-Fi) abre `http://IP-DEL-THINKPAD:8080/index.html`.

## Servirla por Tailscale con HTTPS (recomendado)

Para instalarla como app con todas sus funciones, sírvela con HTTPS dentro de tu tailnet:

```powershell
# 1. Sirve la carpeta en local (puerto 8080, como arriba)
# 2. Publícala solo dentro de tu red Tailscale con HTTPS:
tailscale serve --bg 8080
```

Luego abre en Safari del iPhone `https://thinkpad.<tu-tailnet>.ts.net` (MagicDNS; el nombre exacto lo ves en la consola de Tailscale). **No uses `tailscale funnel`:** eso la expone al internet público.

**Ojo (revisión 3-dic-2026): HTTPS y endpoints `http://` no se mezclan.** Si la PWA abre por `https://…ts.net`, Safari bloquea las llamadas a `http://100.x.y.z:11434` (contenido mixto) y la app dice que no conecta. Sirve también cada endpoint por HTTPS dentro de la tailnet, en otro puerto, por ejemplo Ollama:

```powershell
tailscale serve --bg --https=11435 http://127.0.0.1:11434   # revisa la sintaxis con: tailscale serve --help
```

y en Ajustes pon `https://thinkpad.<tu-tailnet>.ts.net:11435`. Así Ollama se queda en `127.0.0.1` (no hace falta `OLLAMA_HOST` en la IP de Tailscale). Además Ollama solo acepta navegadores de orígenes permitidos: agrega la variable de usuario `OLLAMA_ORIGINS` = `https://thinkpad.<tu-tailnet>.ts.net` y reinicia Ollama.

## Instalarla en el iPhone

1. Abre la URL en **Safari** (tiene que ser Safari, no Chrome).
2. **Compartir → Añadir a pantalla de inicio.**
3. Abre "Mis Agentes" desde el icono. Se abre a pantalla completa, como una app.

No hay prompt automático de instalación en iOS: el paso manual desde Compartir es obligatorio.

## Configurarla (dentro de la app, en Ajustes)

- **Agente:** Ollama local / OpenClaw / Hermes.
- **Tipo de endpoint:** `ollama` (usa `POST /api/chat`) u `openai` (usa `POST /v1/chat/completions`, para el gateway de OpenClaw o el API Server de Hermes).
- **URL del endpoint:** la IP de Tailscale del ThinkPad + puerto. Ejemplos:
  - Ollama: `http://100.x.y.z:11434` (con `OLLAMA_HOST=100.x.y.z:11434` en el ThinkPad).
  - OpenClaw: `http://100.x.y.z:18789` (requiere `httpApi.enabled` y token del gateway; ver nota abajo).
  - Hermes API Server: la URL donde levantes su API Server.
- **Modelo:** `qwen2.5:7b` por defecto (cámbialo si usas otro).
- **Token (opcional):** solo si el endpoint lo exige (OpenClaw `/v1` pide el token del gateway). Se guarda solo en tu iPhone, nunca sale de ahí salvo hacia tu propio ThinkPad.

Botón **"Probar conexión"**: verifica que el endpoint responde antes de chatear.

## Límites honestos

- **Sin segundo plano:** la PWA no corre cerrada ni actualiza sola. Los avisos te llegan por Telegram (el bot te escribe), que es el canal fiable.
- **Sin push propio:** las notificaciones push de PWA en iOS 16.4+ no necesitan membresía de Developer, pero exigen un servidor de push. Esta app no lo trae: usa Telegram para avisos.
- **HTTP en red local:** si la sirves por `http://` en tu Wi-Fi, funciona como página web, pero el service worker (offline) exige contexto seguro (HTTPS o localhost). Por eso se recomienda `tailscale serve` con HTTPS.
- **El ThinkPad debe estar encendido** para que la app responda. Si está apagado o suspendido, verás el error de conexión en la app.
