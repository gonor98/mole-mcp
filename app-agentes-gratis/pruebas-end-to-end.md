# Pruebas end-to-end — verificar que cada pieza responde (ThinkPad)

**Fecha:** 2 dic 2026. **Dónde se corre:** en el ThinkPad de Gonzalo (Windows, usuario `jdavi`), salvo que se indique lo contrario. **Objetivo:** probar pieza por pieza, en orden, y saber exactamente qué falla si algo no responde. Ninguna prueba necesita tarjeta ni cuenta de pago. Si una prueba no se puede hacer desde aquí (esta VM), lo dice: se corre en el ThinkPad.

> Regla: si una prueba falla, no sigas a la siguiente. Anota el error exacto y
> corrígelo antes de continuar. Los comandos de instalación no están en este
> archivo: se copian de las páginas oficiales (docs.openclaw.ai, hermes-agent,
> ollama.com) como indica `guia-thinkpad.md`.

## 0. Antes de empezar (requisitos)

- [ ] ThinkPad encendido, con internet y con corriente conectada (no solo batería).
- [ ] Ollama, OpenClaw y Hermes instalados según `guia-thinkpad.md`.
- [ ] Bot de Telegram creado con @BotFather (token guardado solo en el ThinkPad).
- [ ] Tailscale instalado en ThinkPad y iPhone con la misma cuenta (Gmail personal).
- [ ] `openclaw.json` copiado a `C:\Users\jdavi\.openclaw\openclaw.json` con tus valores (no el de ejemplo con `TU_...`).

## 1. Ollama (cerebro local)

```powershell
ollama list
ollama run qwen2.5:7b "Di hola en una linea"
curl http://127.0.0.1:11434/api/tags
```

- ✅ `ollama list` muestra `qwen2.5:7b` (y `llama3.1:8b` si lo bajaste).
- ✅ El modelo responde en menos de ~2 min (en CPU es lento; si tarda más de 5 min, revisa RAM).
- ✅ `curl` devuelve JSON con la lista de modelos.
- ❌ Si `ollama list` está vacío: `ollama pull qwen2.5:7b` y repite.
- ❌ Si el puerto no responde: Ollama no está corriendo; arráncalo y repite.

## 2. OpenClaw (config + gateway)

```powershell
openclaw config validate
openclaw doctor
openclaw security audit
```

- ✅ `config validate` sin errores. Si rechaza un bloque (p. ej. `cron.retry` o `"api": "openai"`), quita o ajusta ese bloque según `docs.openclaw.ai` y repite.
- ✅ `doctor` marca Node, Ollama y Telegram como OK.
- ✅ `security audit` muestra el perfil y las políticas efectivas (`exec.ask: always`, workspace solo).

Luego arranca el gateway:

```powershell
openclaw gateway
```

- ✅ Abre `http://127.0.0.1:18789` en el navegador: se ve la Control UI.
- ✅ `curl http://127.0.0.1:18789/health` responde (o la ruta de salud que muestre `doctor`).
- ❌ Si el puerto 18789 no responde: revisa que no haya otro proceso y que el gateway no haya fallado al arrancar (mira el log en la terminal).

## 3. Telegram (hablarle al agente)

1. En Telegram, abre el chat de tu bot y escribe `/start` y luego: `Hola, ¿qué modelo eres y qué hora es en Guadalajara?`
2. ✅ El bot responde en español, se identifica como tu agente y da la hora correcta (America/Mexico_City).
3. Pídele: `Haz un resumen de una línea de qué es ndg studio`.
4. ✅ Responde con un resumen correcto (sin inventar precios ni cifras).
5. Pídele algo que exige aprobación, p. ej.: `Manda un correo a un prospecto ofreciendo una web`.
6. ✅ NO lo envía: te presenta el borrador y el envío lo haces tú (o Nat). Si lo enviara solo, para el gateway y revisa `AGENTS.md` y `tools.exec.ask`.

**Prueba de allowlist:** pide a otra persona (o desde otra cuenta) que le escriba al bot.
- ✅ El bot no responde (o deniega). Si responde, revisa `dmPolicy: allowlist` y `allowFrom`.

## 4. Cambio de modelo (local → nube gratis)

Primero activa UN proveedor gratis (p. ej. Groq: crea la key en console.groq.com, sin tarjeta, y ponla en `openclaw.json` en `models.providers.groq.apiKey`). Luego:

1. Por Telegram: `Usa Groq y dime en una línea qué es un T4 de NVIDIA`.
2. ✅ Responde rápido (Groq es mucho más rápido que el local) y menciona que usó Groq, o el cambio se ve en la Control UI.
3. Repite con Gemini si activaste su key (`gemini-3.5-flash-lite`; `gemini-2.5-flash` ya se redirige solo a ese modelo).
4. ✅ Responde y el modelo usado es el de Gemini.

**Prueba de fallback por límite:** no se puede forzar un 429 sin gastar el cupo. En su lugar, quita temporalmente la key de Groq (pon `TU_API_KEY_GROQ`) y pide una tarea corta:
- ✅ El agente avisa que Groq no está disponible y sigue con el siguiente fallback (o con el local), sin quedarse callado. Vuelve a poner la key después.

## 5. Hermes (gateway + Local Models + API)

```powershell
hermes gateway status
hermes cron list
```

- ✅ El gateway responde y el dashboard abre en `http://127.0.0.1:9119`.
- ✅ En el dashboard, Local Models muestra al menos un modelo en verde (o ámbar) descargado.
- ✅ `hermes cron list` muestra las rutinas que creaste (ver `hermes-agente/rutinas.md`).
- ❌ La pestaña Chat del dashboard no funciona en Windows nativo (necesita WSL2): es un límite conocido, usa Telegram en su lugar.

**Prueba del API Server (inyección externa):**

```powershell
curl http://127.0.0.1:8642/health
```

- ✅ Responde OK. Si no, revisa `API_SERVER_ENABLED=true` en la config de Hermes.
- (La inyección de una tarea completa por `POST /v1/chat/completions` se prueba cuando el watcher de Hermes exista; hoy el flujo Mole → agente usa OpenClaw.)

**Prueba de SalesPilot:** pide por Telegram que prepare (no envíe) un correo de prospección.
- ✅ Te presenta el borrador y espera tu aprobación. Nunca envía solo. Recuerda el tope: 5 emails/día por marca.

## 6. Watchdog y autostart (siempre prendido)

1. Cierra a propósito el gateway de OpenClaw (Ctrl+C en su terminal).
2. Espera 5 minutos (el watchdog corre cada 5 min por Task Scheduler).
3. ✅ El gateway vuelve a responder en `http://127.0.0.1:18789` y el log del watchdog registra el reinicio.
4. Repite con Ollama (cierra Ollama, espera, verifica `:11434`).

**Prueba de reinicio completo:**
1. Reinicia el ThinkPad.
2. Espera 3–5 minutos tras iniciar sesión.
3. ✅ Sin tocar nada: Ollama responde, OpenClaw responde, Hermes responde, y el bot de Telegram contesta un "hola".
4. ❌ Si algo no levantó, abre Task Scheduler y revisa la tarea que falló (ver `always-on/autostart.md`).

## 7. PWA "Mis Agentes" (iPhone)

1. En el iPhone (con Tailscale activo), abre en Safari la URL de la PWA servida desde el ThinkPad.
2. ✅ Se ve el chat, eliges "Ollama local" y el modelo responde.
3. Cambia a "OpenClaw" y escribe un mensaje.
4. ✅ Responde por el gateway (a través de Tailscale).
5. Añade a pantalla de inicio (Compartir → Añadir a pantalla de inicio) y abre desde el icono.
6. ✅ Se abre como app, sin barra de Safari.
7. Apaga Tailscale en el iPhone y prueba de nuevo en la misma Wi-Fi.
8. ✅ Solo funciona en la misma Wi-Fi sin Tailscale; con Tailscale funciona desde cualquier lugar (si el ThinkPad está encendido).

## 8. Flujo Mole → agente (tareas por GitHub)

1. Escribe aquí en el chat: "Mole, deja una tarea de prueba para OpenClaw".
2. Mole la deja como archivo en `estacion-ia/Cerebro-IA/tareas/` (con tu aprobación).
3. Espera hasta 15 min (sync) + 1 min (watcher).
4. ✅ El bot de Telegram te escribe el resultado de la tarea.
5. ❌ Si no llega nada en 20 min: en el ThinkPad revisa que `sync-tareas.ps1` haya bajado el archivo a la bandeja local y que `watcher-tareas.py` esté corriendo (ver `como-mole-da-ordenes.md`).

## 9. GPU gratis por sesiones (Kaggle / Colab) — solo cuando haga falta

No se prueba en el arranque: solo cuando haya un trabajo pesado.

1. Abre el notebook de ejemplo de `gpu-gratis/guia-kaggle-colab.md`.
2. ✅ Corre en Kaggle con GPU T4 y guarda el resultado en `/kaggle/working/` (o en Drive si es Colab).
3. ✅ Al cerrar, la sesión termina: nada queda "prendido" (es lo esperado: GPU por sesiones, no always-on).

## Checklist final (todo ✅ = funciona)

- [ ] 1. Ollama responde en :11434
- [ ] 2. OpenClaw valida config y responde en :18789
- [ ] 3. Telegram contesta y solo te contesta a ti; no envía nada solo
- [ ] 4. Cambio local → Groq → Gemini funciona; el fallback avisa si algo se agota
- [ ] 5. Hermes responde en :9119 y :8642; SalesPilot solo con aprobación
- [ ] 6. Watchdog reinicia lo caído; tras reiniciar el ThinkPad todo vuelve solo
- [ ] 7. PWA en el iPhone funciona por Tailscale y como icono
- [ ] 8. Una tarea de Mole llega por Telegram
- [ ] 9. (Cuando toque) Kaggle/Colab corren el trabajo pesado y guardan el resultado

Si todo está en ✅, el sistema está vivo. Si algo quedó en ❌, anota el error exacto y dilo en el chat: lo corregimos con el mensaje de error en mano.
