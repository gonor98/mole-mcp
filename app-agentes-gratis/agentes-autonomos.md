# Agentes autónomos — diseño (OpenClaw + Hermes, gratis, siempre prendidos)

**Fecha:** 2 dic 2026. **Extiende:** `arquitectura.md` (no la sustituye). **Meta:** agentes que trabajen solos, siempre prendidos y al pendiente, hablándoles por Telegram, sin pagar suscripción mensual.

## La idea en una frase

Tres agentes con papeles distintos sobre el mismo hub (el ThinkPad): **OpenClaw** es el operador general que contesta por Telegram y ejecuta tareas; **Hermes** es el operador de ventas y cobranza local; **Mole** es el director, que les deja tareas desde el chat y trabaja con modelos grandes. El cerebro es local primero (Ollama) y nube gratis de refuerzo cuando el 7B no llega. Nada de esto vive en la nube por sí solo: si el ThinkPad se apaga, todo se apaga.

## Qué agente hace qué

| Agente | Papel | Dónde vive | Habla por | Cerebro |
|---|---|---|---|---|
| **OpenClaw** | Operador general: responde, clasifica, redacta, vigila, ejecuta tareas y crons | ThinkPad, gateway :18789 | Telegram (bot propio) + Control UI | Ollama qwen2.5:7b primero; Groq / Gemini gratis de refuerzo |
| **Hermes** | Ventas y operación: SalesPilot (prospección), Cash Desk (cobranza por CSV), rutinas | ThinkPad, gateway + dashboard :9119 | Telegram (gateway) | Local Models (llama.cpp) |
| **Mole** | Director: prepara tareas, audita, usa modelos grandes, deja trabajo en GitHub | Esta VM + GitHub | Este chat | Modelos grandes (Claude) |
| **AI World** | El mapa, no un agente: panel estático `Cerebro-IA/mundo-ia.html` en estacion-ia | estacion-ia (web) | — | — |

## Acceso "full" — qué significa con precisión

"Full" no significa acceso sin límites ni a todo internet. Significa esto, y nada más:

- **Archivos del ThinkPad:** OpenClaw y Hermes leen y escriben solo dentro de su workspace (`~/.openclaw/workspace`). Fuera de ahí, solo con aprobación de Gonzalo. `tools.exec.ask: "always"` en OpenClaw y `approvals.mode: manual` recomendado en Hermes: cada comando de shell se presenta y espera su "sí".
- **Repos por GitHub / mole-mcp:** Mole escribe tareas en `estacion-ia/Cerebro-IA/tareas/`; el ThinkPad las baja con `sync-tareas.ps1` y `watcher-tareas.py` se las inyecta a OpenClaw por su webhook local (`POST /hooks/agent`). Hermes recibe tareas por su API Server (`:8642`, `POST /v1/chat/completions`).
- **Gmail / Calendar:** solo lectura y solo si Gonzalo activa la skill y la cuenta en su máquina (`gog` en OpenClaw; SMTP + contraseña de aplicación en SalesPilot). Mole NO entrega sus credenciales a los agentes locales.
- **Enviar / publicar / pagar:** NUNCA solos. Regla de oro en `openclaw-agente/AGENTS.md`: lo que sale del ThinkPad hacia otra persona o hacia dinero es borrador + aprobación explícita de Gonzalo por Telegram. SalesPilot y Cash Desk lo exigen por diseño (SalesPilot: tope 5 emails/día por marca; Cash Desk: solo lee CSVs, nunca conecta con el banco).
- **Cuentas y tokens:** cada token (Telegram, Groq, Gemini, etc.) lo crea Gonzalo en su dispositivo y nunca se comparte en el chat ni se sube a GitHub. Todos los archivos de este proyecto llevan solo placeholders `TU_...`.

## Cerebro: local primero, nube gratis de refuerzo

Orden de prioridad (ver `modelos-gratis/proveedores-openclaw.md` y `modelos-gratis/planes-gratis.md`, verificados 2 dic 2026 y corregidos el 3 dic con el radar del equipo, `Cerebro-IA/RADAR-IA-2026-11-29.md` y `Cerebro-IA/radar/hallazgos-2026-11-29.json` (estacion-ia)):

1. **Ollama local, qwen2.5:7b** — siempre gratis, sin internet, sin cupo. Lento en CPU (i5), pero nunca se acaba. Para clasificar, resumir, redactar y tareas cortas.
2. **Groq, `openai/gpt-oss-120b`** — APTO, sin tarjeta. El más rápido; 30 RPM / 1.000 req/día / **8K tokens/min** / 200K tokens/día (una llamada de más de ~8K tokens falla). Para respuestas cortas y tool calling.
3. **Google Gemini, `gemini-3.5-flash-lite`** — APTO, sin tarjeta. ~500 req/día observados y contexto de 1M tokens (`gemini-2.5-flash` se redirige solo a este modelo desde el 1-dic-2026). Para lo difícil, `gemini-3.8-flash` o `gemini-4-hydrogen` (20 req/día).
4. **GitHub Models (tier Low)** — APTO CON PEROS. 15 RPM / 150 req/día; Gonzalo ya tiene cuenta (gonor98); solo prototipado.
5. **NVIDIA NIM, OpenRouter :free, SambaNova, Cloudflare** — reservas con cupo bajo o solo prototipado.
6. **Cerebras** — solo si su consola no pide tarjeta. **Mistral quedó DESCARTADO:** ya no da API gratis (radar del 29-nov).

**Descartados con fuente:** Hugging Face Inference Providers (0 créditos gratis desde otoño 2026), Together AI (exige compra mínima USD 15), Fireworks AI, Chutes y Mistral (sin API gratis desde nov 2026). Las guías viejas que los prometen están desactualizadas.

**Regla de cambio de modelo:** si un proveedor devuelve 429 (límite alcanzado), el agente pasa al siguiente fallback y avisa por Telegram cuál se agotó. El local nunca devuelve 429: es el suelo.

## Nube + GPU gratis — lo honesto

No existe GPU gratis siempre prendida. Lo verificado (ver `gpu-gratis/README.md`):

| Necesidad | Opción gratis real | Límite exacto |
|---|---|---|
| Trabajo pesado puntual (entrenar, inferencia grande) | **Kaggle Notebooks** | ~30 h GPU/semana; sesión máx. 12 h; 2× T4; se detiene a los 20 min inactiva |
| Trabajo pesado puntual | **Google Colab gratis** | Sesión máx. 12 h; T4 no garantizada; cuota semanal no publicada; prohibido usarlo como servidor |
| Relevo always-on ligero (sin GPU) | **Oracle Cloud Always Free** | 2 OCPU + 12 GB RAM; 200 GB disco; te reclama la VM si 7 días con uso <20% |
| Relevo ligero | **El propio ThinkPad encendido** | Es el hub; sin él nada responde |

Qué corre dónde: lo pesado va a Kaggle/Colab **por sesiones** (el agente decide cuándo, con el árbol de decisión en `gpu-gratis/guia-kaggle-colab.md`); lo que debe estar siempre despierto (gateway, Telegram, watchdog) vive en el ThinkPad, con el relevo Oracle solo para un vigilante ligero sin GPU. Hugging Face gratis ya no da inferencia (0 créditos); Render duerme a los 15 min; Railway es trial; Fly.io no se pudo verificar como gratis.

## Always-on — cómo se logra y qué lo rompe

Capas (ver `always-on/README.md`):

1. **ThinkPad encendido** (o en suspensión con Wake-on-LAN, no garantizado). Sin esto, nada.
2. **Task Scheduler:** 5 tareas — Ollama al inicio, OpenClaw con retraso 30 s, Hermes con retraso 1 min, sync de tareas cada 15 min, watchdog cada 5 min. Con reintentos.
3. **Watchdog (`always-on/watchdog.ps1`):** vigila los puertos 11434 (Ollama), 18789 (OpenClaw) y 9119 (Hermes); registra en log y reinicia lo caído.
4. **Tailscale:** red privada iPhone ↔ ThinkPad para la PWA y el acceso remoto. Plan Personal $0 (re-verificar en tailscale.com/pricing: la página dio 403 dos veces).
5. **Relevo Oracle (opcional):** un vigilante ligero que avisa por Telegram si el ThinkPad deja de responder.

**Qué lo rompe (honesto):** si el ThinkPad se apaga, se suspende o se va la luz, Telegram no responde, los crons no corren y la PWA no conecta. Al encender, Task Scheduler levanta todo solo en el orden correcto; el agente avisa por Telegram "estuve apagado de X a Y". El arranque automático del gateway de Hermes en Windows nativo no está documentado oficialmente (solo Linux/macOS): es lo principal a verificar en la máquina antes de prometer "siempre prendido".

## Cómo les hablas por Telegram

- **OpenClaw:** abre el chat del bot y escribe en lenguaje natural. Solo tu ID numérico está en la allowlist: nadie más puede escribirle. En grupos solo responde si lo mencionan.
- **Hermes:** mismo esquema por su gateway (allowlist / pairing por DM con código de 1 h).
- **Qué pueden hacer solos:** leer y resumir, redactar borradores, organizar, vigilar y avisar, ejecutar crons de revisión.
- **Qué exige tu "sí":** enviar, publicar, pagar, borrar, crear cuentas, ejecutar comandos que modifiquen el sistema. Te llega el borrador o la propuesta por Telegram y esperas a que digas que sí.
- **Mole → agentes:** escribes aquí, Mole prepara la tarea y, con tu aprobación, la deja en `estacion-ia/Cerebro-IA/tareas/`; el ThinkPad la baja y se la inyecta a OpenClaw. El resultado vuelve por Telegram o Mole lo reporta aquí.

## Tabla de costos reales

| Concepto | Ruta $0 (esta arquitectura) | Lo que costaría la alternativa |
|---|---|---|
| Cerebro local | Ollama qwen2.5:7b — $0 | API Claude/OpenAI por uso |
| Cerebro nube (refuerzo) | Groq + Gemini free tier — $0 | Los mismos proveedores de pago por uso |
| Agentes | OpenClaw + Hermes (MIT) — $0 | No hay versión de pago obligatoria |
| App iPhone | PWA — $0 | App nativa: Apple Developer $99/año + Mac |
| Red privada | Tailscale Personal — $0* | Standard $8/usuario/mes (verificar) |
| GPU por sesiones | Kaggle / Colab gratis — $0 | GPU en la nube por hora |
| Relevo always-on | Oracle Always Free — $0 | VM pequeña ~USD 5–10/mes |
| Mensajería | Telegram — $0 | — |
| **Total mensual recurrente** | **$0** | — |

\* Tailscale $0 por re-verificar en su página oficial. Costos no monetarios: electricidad del ThinkPad encendido y tiempo de setup. Con la meta de $200,000 MXN antes del 20 dic, primero Telegram + un modelo local; lo demás después.

## Estructura de archivos (en este repo, `app-agentes-gratis/`)

| Carpeta / archivo | Qué es |
|---|---|
| `agentes-autonomos.md` | Este diseño |
| `pruebas-end-to-end.md` | Procedimiento de prueba pieza por pieza en el ThinkPad |
| `openclaw-agente/` | Config completa de OpenClaw (con proveedores gratis), AGENTS.md, MEMORY.md, skills, crons |
| `hermes-agente/` | Config y rutinas de Hermes, SalesPilot, límites |
| `modelos-gratis/` | Tabla de planes gratis, snippets de proveedores, conexiones |
| `gpu-gratis/` | GPU por sesiones (Kaggle/Colab) y relevo Oracle |
| `always-on/` | Autostart, watchdog, checklist de siempre prendido |
| `pwa/` | App "Mis Agentes" para iPhone |
| `watcher-tareas.py`, `sync-tareas.ps1` | Puente Mole → OpenClaw |

## Pendientes (no bloquean el arranque)

- **Hermes — arranque automático en Windows:** sin documentación oficial; verificar en la máquina.
- **OpenClaw — versión de Node:** docs en caché vs notas recientes (24.16+ o 26.1+); verificar con `openclaw doctor`.
- **Sintaxis exacta** de algunos bloques de config y de `openclaw cron add`: validar con `openclaw config validate` en el ThinkPad.
- **Velocidad real del 7B en ese i5:** medir con `ollama run`.
- **Tailscale:** re-verificar el plan gratuito en tailscale.com/pricing (403 dos veces).
- **SignalDesk:** sin ficha oficial — no instalar.
- **Claude Code Remote Control:** sin activar; decisión de Gonzalo.
- **El flujo Mole → OpenClaw** está construido pero no probado en su máquina.
