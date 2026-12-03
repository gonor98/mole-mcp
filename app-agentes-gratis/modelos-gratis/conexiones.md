# Conexiones — qué funciona sin credenciales y qué exige cuenta de Gonzalo

> Fecha: **2 de diciembre de 2026**. Parte del paquete `modelos-gratis/`.
> Regla de oro: **Mole y el agente OpenClaw nunca crean cuentas a nombre de
> Gonzalo ni usan sus contraseñas, 2FA o tokens.** Todo lo de la parte B lo
> crea Gonzalo en su ThinkPad o en su iPhone, y solo pega la key donde se indica.

## A. Qué se puede conectar SIN credenciales (ni cuenta ni key)

Todo esto lo puede usar el agente OpenClaw (o un script en el ThinkPad) tal cual,
sin que Gonzalo haga nada.

### 1. Búsquedas web

- **DuckDuckGo HTML / Lite** — `https://html.duckduckgo.com/html/?q=...` y
  `https://lite.duckduckgo.com/lite/?q=...`: búsqueda web sin key. Es la vía
  más simple para que el agente busque sin credenciales.
- **Wikipedia / Wikimedia** — API pública sin key:
  `https://es.wikipedia.org/w/api.php?action=query&...` (para consultas
  puntuales) y `https://es.wikipedia.org/wiki/...` para leer artículos.
  Límite orientativo: no abusar; uso normal de agente no lo alcanza.
- **Brave Search API** tiene tier gratis, pero **sí exige key** (ver parte B).
- Lo que NO se puede sin key: Google Custom Search (exige key + CX), Bing
  Search API (exige key de Azure).

### 2. Feeds RSS / Atom

Cualquier feed RSS/Atom público se lee con una petición HTTP normal, sin
autenticación. Fuentes útiles para el trabajo de Gonzalo:

- **Google News RSS** (por tema o búsqueda, en español):
  `https://news.google.com/rss/search?q=...&hl=es-419&gl=MX&ceid=MX:es-419`
- **Blogs y medios** con feed público (ej. blogs de tecnología, convocatorias).
  Cada sitio publica su feed normalmente en `/feed`, `/rss` o `/atom.xml`.
- **GitHub**: releases y commits por Atom sin key, ej.
  `https://github.com/gonor98/estacion-ia/commits/main.atom` y
  `https://github.com/gonor98/estacion-ia/releases.atom`.
- **YouTube**: feed Atom público por canal (se necesita el ID del canal):
  `https://www.youtube.com/feeds/videos.xml?channel_id=...`.
- El agente puede vigilar estos feeds con un cron job (ver `cron-ejemplos.md`
  del paquete `openclaw-agente/`) y avisar por Telegram cuando haya algo nuevo.
  Sin key, sin cuenta, sin coste.

### 3. GitHub público (lectura)

- **API REST pública sin autenticación**: `https://api.github.com/repos/{owner}/{repo}`
  (ej. `https://api.github.com/repos/gonor98/estacion-ia`). Sin token el límite
  es **60 requests/hora por IP**; con el token de Gonzalo sube a 5.000/hora.
- **Contenido raw sin key**: `https://raw.githubusercontent.com/{owner}/{repo}/{rama}/{ruta}`.
- **Clonar repos públicos** por HTTPS sin credenciales:
  `git clone https://github.com/gonor98/estacion-ia.git`.
- Los repos **privados** de Gonzalo sí exigen autenticación (ver parte B:
  CLI `gh`).

### 4. APIs públicas sin key (útiles para el agente)

| API | Qué da | URL base / ejemplo |
|---|---|---|
| Open-Meteo | Clima actual y pronóstico (Guadalajara, etc.), sin key | `https://api.open-meteo.com/v1/forecast?latitude=20.67&longitude=-103.35&current=temperature_2m` |
| REST Countries | Datos de países | `https://restcountries.com/v3.1/name/mexico` |
| exchangerate-api (open) | Tipos de cambio USD/MXN | `https://open.er-api.com/v6/latest/USD` |
| GitHub público | Ver sección 3 | `https://api.github.com/...` |
| Hacker News | Noticias y hilos de tecnología | `https://hacker-news.firebaseio.com/v0/topstories.json` |
| NASA APOD (con key demo) | Foto astronómica del día; la key `DEMO_KEY` funciona con límite bajo | `https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY` |
| DuckDuckGo Instant Answer | Respuestas rápidas | `https://api.duckduckgo.com/?q=...&format=json` |

- **Webhooks entrantes (hooks de OpenClaw)**: el gateway ya trae hooks
  activados en el `openclaw.json` del paquete. Un script local (como
  `watcher-tareas.py`) puede inyectar tareas con una petición HTTP local y el
  token del hook. Eso no es una "conexión externa": es local, sin cuenta.
- **Telegram**: recibir y responder mensajes solo exige el token del bot
  (ver parte B, es lo único que el bot necesita para existir).

### 5. Modelos locales (sin nube)

- **Ollama** (`http://127.0.0.1:11434`): ya instalado en el ThinkPad, modelo
  `qwen2.5:7b`. Sin cuenta, sin key, sin internet. Es el cerebro por defecto.
- **Pollinations Classic** (sin cuenta ni key, ver `planes-gratis.md`):
  `https://text.pollinations.ai/...` — 1 request cada 45 s por IP. Solo como
  último recurso manual, no como backend del agente.

## B. Qué exige cuenta / key que SOLO Gonzalo puede crear

Ninguna de estas keys la puede crear Mole ni el agente: cada una está ligada a
una cuenta personal de Gonzalo (email, teléfono o GitHub). Él las crea, copia
el valor en el campo indicado del `openclaw.json` en su ThinkPad, y **nunca**
las pega en el chat ni en GitHub.

### B1. Telegram — el bot (obligatorio para hablar con el agente)

- **Registro:** en Telegram, hablar con **@BotFather** → `/newbot` → elegir
  nombre → copiar el token que devuelve.
- **Dónde va:** `channels.telegram.botToken` = `TU_BOT_TOKEN_DE_BOTFATHER`,
  y `channels.telegram.allowFrom` + `commands.ownerAllowFrom` = su ID numérico
  de Telegram (se obtiene hablando con **@userinfobot**; es un número, no el
  @username).
- **Si no lo crea:** el agente funciona en local (Control UI en
  `http://127.0.0.1:18789`) pero **nadie puede hablarle por Telegram** ni
  recibir avisos en el iPhone. Es el paso más importante del proyecto.

### B2. Groq — refuerzo rápido (recomendado, 2º en prioridad)

- **Registro:** https://console.groq.com/ → Sign up (email o Google) → API Keys → Create API Key.
- **Dónde va:** `models.providers.groq.apiKey` = `TU_API_KEY_GROQ`.
  Snippet en `proveedores-openclaw.md`, sección 2.
- **Si no la crea:** el agente sigue funcionando con Ollama local y Gemini (si
  esa key sí existe). Se pierde el modelo en nube más rápido (gpt-oss-120b,
  1.000 req/día).

### B3. Google AI Studio — Gemini (recomendado, 3º en prioridad)

- **Registro:** https://aistudio.google.com/apikey → "Create API key" (cuenta
  de Google, sin tarjeta). Ojo: la key queda ligada a un proyecto de Google
  Cloud; no activar facturación.
- **Dónde va:** `models.providers.gemini.apiKey` = `TU_API_KEY_GEMINI`.
  Snippet en `proveedores-openclaw.md`, sección 3.
- **Si no la crea:** se pierde el contexto largo gratis (1M tokens) y unos 500
  req/día de `gemini-3.5-flash-lite` (observado; `gemini-2.5-flash` se redirige a
  ese modelo desde el 1-dic-2026, según el radar del 29-nov). El agente sigue con
  Ollama + Groq.

### B4. GitHub Models — acceso multi-modelo (fácil, ya tiene cuenta)

- **Registro:** https://github.com/settings/personal-access-tokens →
  "Generate new token" (fine-grained) → solo el permiso **`models:read`** →
  copiar el token. Es un token de su cuenta gonor98; no usar su token con
  más permisos.
- **Dónde va:** `models.providers.github-models.apiKey` =
  `TU_GITHUB_PAT_MODELS_READ`. Snippet en `proveedores-openclaw.md`, sección 4.
- **Si no lo crea:** se pierde el acceso gratis a GPT/Llama/DeepSeek para
  comparar modelos (150 req/día en tier Low). No afecta al resto.

### B5. GitHub CLI (`gh`) — repos privados y pipeline (skill `github`)

- **Registro:** no es una key web: en el ThinkPad, instalar `gh` y correr
  `gh auth login` (abre el navegador, Gonzalo autoriza con su cuenta gonor98).
- **Dónde va:** no va en `openclaw.json`; es la autenticación local del CLI.
- **Si no lo hace:** la skill `github` no puede leer sus repos privados
  (estacion-ia, mole-mcp) ni preparar commits. El agente solo ve repos públicos.

### B6. Google (`gog`) — Gmail, Calendar, Drive (skill `gog`)

- **Registro:** instalar el CLI `gog` y hacer OAuth con su cuenta de Google
  (abre el navegador, Gonzalo autoriza). Solo él puede autorizar su cuenta.
- **Dónde va:** no va en `openclaw.json`; es OAuth local.
- **Si no lo hace:** no hay resumen matutino de Gmail ni revisión de respuestas
  de prospectos desde el agente. El agente sigue redactando borradores, pero
  sin leer el correo.

### B7. NVIDIA NIM (opcional, 5º en prioridad)

- **Registro:** https://build.nvidia.com/ → Sign in (cuenta NVIDIA Developer
  Program, con verificación de teléfono) → cualquier modelo → "Generate API Key".
- **Dónde va:** `models.providers.nvidia.apiKey` = `TU_API_KEY_NVIDIA`.
  Snippet en `proveedores-openclaw.md`, sección 5.
- **Si no la crea:** se pierde un refuerzo de 40 RPM con modelos grandes. No
  afecta al núcleo (Ollama + Groq + Gemini).

### B8. OpenRouter (opcional, 6º en prioridad)

- **Registro:** https://openrouter.ai/keys → Sign up (email o Google) → crear key.
- **Dónde va:** `models.providers.openrouter.apiKey` = `TU_API_KEY_OPENROUTER`.
  Snippet en `proveedores-openclaw.md`, sección 6.
- **Si no la crea:** se pierde el router multi-modelo `:free` (50 req/día). No se
  compran créditos (regla del dueño: $0).

### B9. Cohere, SambaNova, Cloudflare, Mistral, Cerebras (opcionales)

| Proveedor | Registro | Campo en `openclaw.json` | Si no la crea |
|---|---|---|---|
| Cohere | https://dashboard.cohere.com/ (Trial key automática) | `models.providers.cohere.apiKey` | Se pierde Embed/Rerank para RAG; el cerebro no se ve afectado |
| SambaNova | https://cloud.sambanova.ai/ | `models.providers.sambanova.apiKey` | Se pierde una reserva de 20 req/día; nada más |
| Cloudflare | https://dash.cloudflare.com/ (API Token con permiso Workers AI + Account ID) | `models.providers.cloudflare.apiKey` y `.../TU_ACCOUNT_ID_CLOUDFLARE` en el baseUrl | Se pierde la reserva de 10.000 neuronas/día |
| Mistral | — | — | **No crear:** ya no da API gratis (pide método de pago; radar del 29-nov). Ver `planes-gratis.md`, nota 3 |
| Cerebras | https://cloud.cerebras.ai/ | `models.providers.cerebras.apiKey` | Nada: es solo un trial de USD 5 / 30 días |

### B10. Gmail IMAP/SMTP (skill `himalaya`, alternativa a `gog`)

- **Registro:** en la cuenta de Google de Gonzalo, generar una **contraseña de
  aplicación** (requiere verificación en 2 pasos activa) y ponerla en la
  config de la skill. Solo él puede generarla.
- **Si no la crea:** la skill `himalaya` no funciona; usar `gog` (B6) en su lugar.

## Resumen: el mínimo para arrancar

Para que el agente sea útil, Gonzalo solo necesita crear **3 cosas**:

1. **Bot de Telegram** (B1) — sin esto no puede hablar con el agente.
2. **Key de Groq** (B2) — refuerzo rápido.
3. **Key de Gemini** (B3) — refuerzo con mayor cupo y contexto largo.

Con esas 3 + Ollama local, el agente tiene cerebro local ilimitado y dos
refuerzos en nube gratis. Todo lo demás (B4–B10) es opcional y se añade
cuando haga falta, un proveedor a la vez, verificando cada vez con
`openclaw config validate && openclaw doctor`.
