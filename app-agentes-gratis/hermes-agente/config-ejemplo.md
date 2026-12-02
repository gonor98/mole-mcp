# Configuración de ejemplo — Hermes Agent en el ThinkPad

**Fecha:** 2 dic 2026 · **Hermes Agent v0.23.5** · Windows nativo, usuario `jdavi`
**Regla de oro:** ningún valor de este archivo es real. Todo lo que es secreto aparece como `<PLACEHOLDER>`. Sustituye cada placeholder **en el ThinkPad**, en los archivos reales, y no guardes jamás el archivo ya rellenado en GitHub ni lo pegues en el chat.

Archivos reales en el ThinkPad (rutas Unix según la documentación oficial; en Windows nativo verifica la ruta con `hermes config get model.provider` y `$env:HERMES_HOME` — ver `README.md`):

- `~/.hermes/.env` → secretos (tokens, claves). Permisos restrictivos.
- `~/.hermes/config.yaml` → configuración (modelo, aprobaciones, plugins, cron).
- `~/.hermes/cron/jobs.json` → trabajos programados (mejor crearlos con `hermes cron create`, no a mano).
- `~/.hermes/scripts/` → scripts de cron sin agente (ver `rutinas.md`).

---

## 1. Gateway + Telegram

### 1.1 Qué es el gateway

El gateway es **un solo proceso en segundo plano** que conecta Hermes con todas las plataformas de mensajería configuradas, maneja las sesiones, ejecuta el programador de cron y entrega mensajes de voz. Sin gateway no hay Telegram ni rutinas: es el corazón del modo autónomo.

Canales soportados (documentación oficial): Telegram, Discord, Slack, WhatsApp, Signal, SMS, Email, Home Assistant, Mattermost, Matrix, DingTalk, Feishu/Lark, WeCom, Weixin, BlueBubbles (iMessage), QQ, Yuanbao, Microsoft Teams, LINE, ntfy, y más (20+). **Para Gonzalo solo se configura Telegram**; los demás canales se dejan apagados.

Capacidades de Telegram según la tabla oficial: voz ✅, imágenes ✅, archivos ✅, hilos ✅, indicador de escritura ✅, streaming ✅, reacciones — (no soportadas).

### 1.2 Crear el bot (lo hace Gonzalo, en su iPhone)

1. En Telegram, buscar `@BotFather` (el oficial, con marca de verificación) y enviar `/newbot`.
2. Elegir un nombre visible (p. ej. `Hermes de Gonzalo`) y un nombre de usuario único terminado en `bot` (p. ej. `<TU_NOMBRE_DE_BOT>`).
3. BotFather devuelve el **token del bot**. Es un secreto: guardarlo solo en `~/.hermes/.env`, nunca publicarlo.
4. Obtener tu **ID numérico de usuario** (no es tu @usuario): enviar un mensaje a `@userinfobot`; te responde con tu ID. Guárdalo como `<TU_TELEGRAM_USER_ID>`.

### 1.3 Configuración (asistente guiado, recomendado)

```powershell
hermes gateway setup
```

El asistente recorre las plataformas con selección por flechas, muestra cuáles ya están configuradas y ofrece arrancar/reiniciar el gateway al terminar. Elegir **Telegram**, pegar el token y el ID numérico cuando lo pida.

### 1.4 Configuración manual (alternativa, mismos valores)

En `~/.hermes/.env` (archivo de secretos, nunca en `config.yaml`):

```env
# --- Telegram (gateway) ---
TELEGRAM_BOT_TOKEN=<TOKEN_QUE_TE_DIO_BOTFATHER>
TELEGRAM_ALLOWED_USERS=<TU_TELEGRAM_USER_ID>
# Si algún día se añade otra persona de confianza, se separan con comas:
# TELEGRAM_ALLOWED_USERS=<TU_TELEGRAM_USER_ID>,<ID_DE_OTRA_PERSONA>

# Allowlist global del gateway (misma idea, aplica a todas las plataformas):
GATEWAY_ALLOWED_USERS=<TU_TELEGRAM_USER_ID>

# NUNCA activar esto en una máquina con acceso a terminal:
# GATEWAY_ALLOW_ALL_USERS=true
```

Qué significa cada campo:

| Campo | Qué es | De dónde sale |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Token secreto que identifica a tu bot ante Telegram | `@BotFather` tras `/newbot` |
| `TELEGRAM_ALLOWED_USERS` | Lista de IDs numéricos autorizados a hablarle al bot en Telegram | `@userinfobot` (tu propio ID) |
| `GATEWAY_ALLOWED_USERS` | Allowlist global del gateway, para todas las plataformas | Mismo ID numérico |
| `GATEWAY_ALLOW_ALL_USERS` | Si es `true`, cualquiera puede usar el bot | **No usar jamás**: cualquiera que encuentre el bot manejaría tu terminal |

**Seguridad por defecto (documentación oficial): el gateway niega a todos los usuarios que no estén en una allowlist o emparejados por DM.** No hay que hacer nada para que niegue; hay que hacer algo explícito para que admita.

### 1.5 Emparejamiento por DM (alternativa a la allowlist)

Si alguien no está en la allowlist y le escribe al bot por DM, el bot le responde con un **código de emparejamiento de un solo uso** (caduca en 1 hora). Tú lo apruebas desde la terminal del ThinkPad:

```powershell
hermes pairing approve telegram <CODIGO_DE_EMPAREJAMIENTO>
hermes pairing list
hermes pairing revoke telegram <ID_NUMERICO>
```

Para Gonzalo, que es el único usuario, la allowlist con su ID es suficiente. El emparejamiento queda como vía de reserva (por ejemplo, si cambia de cuenta de Telegram).

### 1.6 Arrancar y dejar corriendo el gateway

```powershell
hermes gateway          # Primer plano (para probar; al cerrar la terminal, se apaga)
hermes gateway status   # Estado del servicio
hermes gateway start    # Arrancar el servicio por defecto
hermes gateway stop     # Pararlo
hermes gateway restart  # Reiniciar (obligatorio tras instalar/enlazar plugins)
```

**⚠️ No verificado en las páginas oficiales consultadas:** `hermes gateway install` está documentado como servicio de usuario en **Linux** (systemd) y servicio launchd en **macOS**; la documentación oficial del gateway no menciona Windows en esa lista. Fuentes secundarias indican que en Windows el gateway corre mientras la sesión está iniciada y el equipo despierto, y que `hermes gateway install` lo arranca al iniciar sesión. **Verifica en la máquina** qué hace `hermes gateway install` en Windows nativo antes de confiar en que arranca solo; si no crea la tarea de inicio, el plan B es una tarea programada de Windows que ejecute `hermes gateway` al iniciar sesión (procedimiento por verificar, no documentado aquí). Mientras tanto: el gateway solo responde cuando el ThinkPad está encendido, con sesión iniciada y sin suspensión. Ver `limites.md`.

Comandos de chat útiles dentro de Telegram (el bot los entiende):

| Comando | Qué hace |
|---|---|
| `/new` o `/reset` | Nueva conversación |
| `/model [proveedor:modelo]` | Ver o cambiar el modelo |
| `/status` | Info de la sesión |
| `/approve` / `/deny` | Aprobar / rechazar un comando peligroso pendiente |
| `/cron list` | Ver las rutinas programadas |
| `/stop` | Detener el agente en curso |
| `/help` | Lista de comandos |

### 1.7 Probar que Telegram funciona

1. `hermes gateway` en primer plano en el ThinkPad.
2. En el iPhone, abrir el chat del bot y escribir `hola, ¿qué modelo estás usando?`.
3. Si responde, parar el gateway (`Ctrl+C`) y arrancarlo como servicio / al inicio de sesión.
4. Probar `hermes send` (ver § 4): no requiere que el gateway esté corriendo en plataformas de token de bot como Telegram.

---

## 2. Local Models (modelo local, $0, sin API key)

### 2.1 Qué es

Hermes descarga y gestiona su propio motor de inferencia (**llama.cpp**), elige la build adecuada de cada modelo para tu hardware y maneja la memoria para que tú no configures tamaños de contexto, capas de GPU ni cuantización. Tú eliges el modelo; Hermes hace el resto. **Nada sale de tu equipo: sin cuenta, sin API key y sin acceso a la red después de descargar el modelo.**

### 2.2 Cómo se instala (en Hermes Desktop)

1. Abrir **Settings → Providers → Local Models** (o elegir *Run models locally* durante el onboarding).
2. Pulsar **Install runtime**. Hermes descarga el build oficial de llama.cpp para tu hardware (unos cientos de MB), lo verifica y lo mantiene actualizado.
3. Elegir un modelo del catálogo y pulsar **Download**.
4. Pulsar **Use**. Los chats nuevos ya corren con el modelo local.

Desde la terminal, `hermes model` → **Local models** hace lo mismo: lista el catálogo valorado para tu máquina (★ marca la recomendación), instala el motor fijado, descarga el modelo con progreso, arranca el servidor y lo pone como modelo por defecto.

### 2.3 Cómo se elige el modelo: el semáforo

Cada modelo del catálogo se valora contra **tu máquina** antes de descargar nada. Cada fila muestra:

- **Memory fit (ajuste de memoria):**
  - 🟢 Verde — *Fits your GPU*: corre entero en la memoria de la GPU.
  - 🟡 Ámbar — *Uses system RAM*: funciona, pero más lento (derramado a RAM del sistema).
  - 🔴 Rojo — *Too big for this machine*: no cabe.
- **Context**: la ventana con la que arranca y el máximo al que puede crecer.
- **Tamaño de descarga** de la build seleccionada para tu hardware.

Reglas documentadas:

- Hermes recomienda el modelo de mayor calidad que corra entero en GPU o memoria unificada a **20 tokens/segundo o más** previstos.
- Los modelos vienen en varias calidades (cuantizaciones). Hermes elige la build de mayor calidad que quepa entera en tu GPU; con menos memoria, una build más compacta del mismo modelo.
- **Nunca ofrece builds por debajo de 4-bit**: si la máquina no puede correr ni la build de 4-bit derramada a RAM, simplemente no puede correr ese modelo.
- Todo modelo recomendado tiene **al menos 64K de contexto**.
- Los modelos inactivos se descargan de la GPU a los **15 minutos** y se recargan solos con el siguiente mensaje.
- El catálogo es un punto de partida: **Find more models** busca en todo Hugging Face, con chequeo de ajuste por archivo; y **Add model file** enlaza un `.gguf` que ya tengas sin copiarlo.

### 2.4 Requisitos de RAM / GPU (documentación oficial)

| Hardware | Qué corre |
|---|---|
| GPU con **8 GB+** de memoria | Los modelos pequeños del catálogo con comodidad |
| GPU con **16 GB+** | Modelos de 27–35B con alta calidad |
| Windows | CUDA (NVIDIA), Vulkan (x64) o CPU |
| Sin GPU dedicada | CPU (o GPU integrada, que comparte la RAM del sistema) |

Guía de Ollama de la propia documentación (referencia útil): mínimo **8 GB de RAM para modelos de 3B**, recomendados **32 GB+ para modelos de 27B+**; 5 GB libres de disco mínimo, 30 GB+ para varios modelos.

**Para este ThinkPad (i5, 16 GB RAM, sin GPU dedicada documentada):** espera que los modelos salgan en **ámbar** (usan RAM del sistema) y que la velocidad sea modesta. Eso sirve para clasificar, resumir, redactar y tareas cortas, que es lo que piden las rutinas de este paquete. No esperes razonamiento largo ni código complejo con un 7–8B en CPU: para eso el modelo local es apoyo, no sustituto de Claude. **La velocidad real se mide en la máquina** (no hay cifra oficial para este i5); la primera prueba es `hermes model` → Local models y un chat de prueba cronometrado.

### 2.5 Configuración (la escribe la interfaz; documentada para CLI)

```yaml
# ~/.hermes/config.yaml (fragmento)
local_runtime:
  enabled: true      # true = arrancar el servidor gestionado con Hermes.
                     # El botón "Use" del escritorio lo pone automáticamente.
  backend: auto      # auto | cuda | metal | vulkan | hip | cpu
  detect_ports: [8081]  # puertos extra donde buscar un llama-server propio
                      # (la detección por defecto solo mira :8080)

# El modelo local como modelo principal usa los ajustes estándar:
# model.provider: llamacpp + model.default (nombre del modelo elegido)
```

Si ya tienes un `llama-server` corriendo, Hermes lo detecta y lo usa en vez de arrancar el suyo. También puedes apuntar a cualquier servidor compatible con OpenAI:

```yaml
providers:
  llamacpp:
    base_url: http://127.0.0.1:8081/v1
    model: <NOMBRE_DE_TU_MODELO_LOCAL>
```

(En la arquitectura general del proyecto, Ollama ya está instalado en el ThinkPad: Hermes puede usarlo como proveedor local con su endpoint OpenAI-compatible. Eso es una vía alternativa al runtime gestionado de llama.cpp; no mezclar ambas a la vez: elige una y deja la otra apagada.)

---

## 3. API Server (inyectar tareas desde fuera, por HTTP)

### 3.1 Qué es

El API Server expone Hermes como un **endpoint HTTP compatible con OpenAI**. Cualquier cliente que hable el formato OpenAI (Open WebUI, LobeChat, LibreChat, o un script en Python) puede conectarse y usar Hermes como backend — con todas sus herramientas (terminal, archivos, búsqueda web, memoria, skills).

**Esta es la vía recomendada para que un programa local le inyecte tareas a Hermes** (por ejemplo, el `watcher-tareas.py` de Mole, que hoy apunta al webhook de OpenClaw). El watcher puede hablarle a Hermes por HTTP sin abrir Telegram.

### 3.2 Activación

En `~/.hermes/.env`:

```env
API_SERVER_ENABLED=true
API_SERVER_KEY=<CLAVE_SECRETA_LOCAL_PARA_EL_API_SERVER>
# Opcional: solo si un navegador debe llamar a Hermes directamente
# API_SERVER_CORS_ORIGINS=http://localhost:3000
```

Arrancar el gateway:

```powershell
hermes gateway
```

Debería aparecer:

```
[API Server] API server listening on http://127.0.0.1:8642
```

- Puerto por defecto: **8642**. Host por defecto: **127.0.0.1** (solo la propia máquina; no lo expongas a la red).
- `API_SERVER_KEY` es el bearer token: cada petición lleva `Authorization: Bearer <API_SERVER_KEY>`. Guárdalo como secreto local; **nunca** lo subas a GitHub ni lo pegues en el chat.

### 3.3 Endpoints exactos (base `http://127.0.0.1:8642`)

| Endpoint | Método | Para qué |
|---|---|---|
| `/v1/chat/completions` | POST | Chat estándar OpenAI (stateless; continuidad opcional con header `X-Hermes-Session-Id`) |
| `/v1/responses` | POST | API Responses de OpenAI (estado en el servidor vía `previous_response_id`) |
| `/v1/responses/{id}` | GET / DELETE | Recuperar / borrar una respuesta guardada |
| `/v1/runs` | POST | Iniciar una ejecución larga (devuelve 202 + `run_id`) |
| `/v1/runs/{id}` | GET | Estado de la ejecución |
| `/v1/runs/{id}/events` | GET | Progreso por SSE (Server-Sent Events) |
| `/v1/runs/{id}/approval` · `/steer` · `/stop` | POST | Aprobar / guiar / detener una ejecución |
| `/v1/models` | GET | Lista el agente como modelo disponible |
| `/v1/capabilities` | GET | Capacidades del API en formato legible por máquina |
| `/api/sessions` | GET / POST | Listar / crear sesiones |
| `/api/sessions/{id}` | GET / PATCH / DELETE | Leer / actualizar / borrar una sesión |
| `/api/sessions/{id}/messages` | GET | Historial de la sesión |
| `/api/sessions/{id}/chat` y `/chat/stream` | POST | Chatear con una sesión persistente |
| `/health` y `/health/detailed` | GET | Salud del servidor |

Headers útiles:

- `Authorization: Bearer <API_SERVER_KEY>` (obligatorio).
- `X-Hermes-Session-Id`: continuidad de sesión en Chat Completions.
- `X-Hermes-Session-Key`: ámbito de memoria a largo plazo / conversación en Runs y Responses.
- `Idempotency-Key`: en `POST /v1/chat/completions` y `POST /v1/responses` evita ejecuciones duplicadas ante reintentos.

### 3.4 Ejemplo: inyectar una tarea desde Python (watcher local)

```powershell
# Prueba rápida en PowerShell (sustituir <API_SERVER_KEY> por la clave real, en la máquina):
curl.exe http://127.0.0.1:8642/v1/chat/completions `
  -H "Authorization: Bearer <API_SERVER_KEY>" `
  -H "Content-Type: application/json" `
  -d '{"model": "hermes-agent", "messages": [{"role": "user", "content": "Resume en 5 lineas el archivo C:\\Users\\jdavi\\tareas\\tarea-001.md y dime el siguiente paso."}]}'
```

```python
# Fragmento para el watcher (Python, solo corre en el ThinkPad):
import os, requests

HERMES_API = "http://127.0.0.1:8642/v1/chat/completions"
KEY = os.environ["HERMES_API_SERVER_KEY"]  # leer de variable de entorno, nunca hardcodear

resp = requests.post(
    HERMES_API,
    headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    json={
        "model": "hermes-agent",
        "messages": [{"role": "user", "content": "<TAREA_INYECTADA_DESDE_EL_WATCHER>"}],
    },
    timeout=600,
)
print(resp.json()["choices"][0]["message"]["content"])
```

Notas de la documentación oficial:

- Las peticiones usan la cola de admisión duradera del gateway.
- Para tareas largas, usa `/v1/runs` y sigue el progreso por SSE en `/v1/runs/{id}/events` (así el watcher no se queda esperando un HTTP largo).
- Hermes necesita un proveedor y backends de herramientas configurados para que el API Server sea útil. Con Local Models eso ya está cubierto en local (sin suscripción de pago). La documentación menciona Nous Portal como la vía de un clic para modelos en la nube + herramientas; **no es necesaria** para este proyecto gratis.
- **Límite de esta vía:** las sesiones de API/webhook son *unattended*: los comandos peligrosos se niegan por defecto (`unattended_mode: deny`). El watcher solo puede pedirle a Hermes trabajo seguro (leer, resumir, redactar, preparar borradores); nada destructivo y ningún envío saldrá sin aprobación humana (ver `limites.md` y `salespilot.md`).

### 3.5 ACP (Agent Client Protocol) — para qué sirve y para qué NO

`hermes acp` arranca un servidor **JSON-RPC por stdio** que habla ACP. Lo usan en producción VS Code (extensión ACP de Zed), Zed y JetBrains con plugin ACP. Expone: creación de sesiones, envío de prompts, streaming de mensajes y llamadas de herramientas, peticiones de permiso, bifurcación de sesión, cancelación y autenticación.

```powershell
hermes acp          # servir ACP por stdio
hermes acp --check  # verificar dependencias e imports del adaptador
hermes acp --setup  # configuración interactiva de proveedor/modelo para ACP
```

**Para este proyecto, ACP no es la vía del watcher**: es stdio (hay que lanzar `hermes acp` como subproceso y hablarle por stdin/stdout), pensado para editores. El watcher de Mole debe usar el **API Server HTTP** (§ 3.3), que es más simple desde Python y no exige un proceso hijo persistente. ACP queda documentado aquí solo para que el coordinador no lo confunda con una API HTTP: **ACP ≠ HTTP; API Server = HTTP.**

---

## 4. `hermes send` (avisos de un solo disparo, sin agente)

Envía un mensaje de una sola vez a una plataforma configurada, sin arrancar un bucle de agente ni gastar una llamada al modelo. Reutiliza las credenciales ya configuradas del gateway. Para plataformas de token de bot (Telegram, Discord, Slack, Signal, SMS, WhatsApp Cloud API) **no requiere que el gateway esté corriendo**: habla directamente con el endpoint REST de la plataforma.

```powershell
hermes send --to telegram "El watcher terminó: <RESUMEN_CORTO>"
hermes send --to telegram --file C:\Users\jdavi\tareas\reporte.md
hermes send --to telegram:123456789 "Mensaje a un chat concreto"
Get-Content reporte.txt | hermes send --to telegram
hermes send --list            # ver destinos configurados
hermes send --list telegram   # solo Telegram
```

- `--to <destino>`: `telegram` (usa el canal principal), `telegram:<chat_id>`, `telegram:<chat_id>:<thread_id>` o `telegram:#nombre-canal`.
- `--file <ruta>`: cuerpo desde un archivo de texto. Para enviar una imagen o documento como adjunto nativo, incluir `MEDIA:<ruta_local>` dentro del texto.
- Códigos de salida: `0` éxito, `1` fallo de entrega, `2` error de uso.

**Uso en este proyecto:** el watcher local puede avisar a Gonzalo por Telegram cuando termina una tarea o cuando algo falla, sin necesidad de una sesión de agente. El agente en sí (con herramientas) se invoca por el API Server (§ 3) o por Telegram.

---

## 5. Cash Desk (cobranza) — configuración mínima

Ver el detalle operativo en la ficha oficial y en `limites.md`. Resumen de instalación y ajustes:

```powershell
hermes plugins install FutureInvoked/cash-desk --enable
hermes gateway restart
```

Ajustes en `~/.hermes/config.yaml`:

```yaml
plugins:
  entries:
    cash-desk:
      settings:
        sender_name: "<NOMBRE_DE_TU_NEGOCIO>"   # obligatorio; firma cada recordatorio
        currency: MXN                            # por defecto EUR; Gonzalo cobra en MXN
        default_language: en                     # documentado: en o cs. Español NO verificado (ver limites.md)
        send_mode: eml                           # eml = guarda .eml para enviarlo tú; smtp = vía tu servidor
        smtp_from: "<TU_CORREO_REMITENTE>"       # obligatorio para enviar
        # smtp_host: <TU_SERVIDOR_SMTP>          # solo en modo smtp
        # smtp_port: 587                         # 587 = STARTTLS, 465 = TLS
        # smtp_user: "<TU_USUARIO_SMTP>"
        # La contraseña va en ~/.hermes/.env como CASHDESK_SMTP_PASSWORD=<PLACEHOLDER>
        eml_outbox: ""                           # vacío = plugin-data/cash-desk/outbox/
        import_dirs: "C:\\Users\\jdavi\\cobranza"  # carpetas de las que cashdesk_import puede leer CSVs
        ignore_balances_below: 10.00             # saldos menores no generan recordatorio automático
```

- Cash Desk **solo lee los CSVs que tú le das** (facturas genéricas, Xero, QuickBooks, Stripe, extractos bancarios). No conecta con tu banco ni con tu contabilidad.
- **Primero probar con la demo incluida** (datos ficticios: 8 clientes, 11 facturas) antes de importar facturas reales.
- Los recordatorios se redactan a los 7, 14, 21 y 28 días de vencido; Figure Lock impide que el modelo cambie importes, números de factura, fechas, IBAN o referencias.
- Nada se envía sin que Gonzalo apruebe el texto exacto (ver `limites.md`).

---

## 6. Comprobación final (checklist)

```powershell
hermes --version
hermes doctor
hermes model            # debe mostrar el modelo local como predeterminado
hermes gateway status   # gateway corriendo
hermes cron list        # rutinas creadas (ver rutinas.md)
hermes plugins list     # hermes-salespilot y cash-desk habilitados
curl.exe http://127.0.0.1:8642/health   # API Server responde (si está activado)
```

Si algo falla, `hermes doctor` es el primer diagnóstico; después, los logs en `~/.hermes/logs/`.
