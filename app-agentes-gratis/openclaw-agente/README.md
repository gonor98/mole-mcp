# README — Agente OpenClaw autónomo de Gonzalo

> Fecha: 2 dic 2026. Paquete de configuración completa de OpenClaw para el proyecto
> "agentes autónomos gratis". Extiende la configuración de ejemplo de
> `app-agentes-gratis/openclaw.json.ejemplo` (no la repite): aquí está la config
> completa, las instrucciones del agente, su memoria inicial, la lista de skills y los
> cron jobs listos para crear. Lo revisa el coordinador y luego se sube a GitHub
> (solo estos archivos de texto, nunca el `openclaw.json` real con tokens).

## Qué es cada archivo

| Archivo | Qué es | Dónde va en el ThinkPad |
|---|---|---|
| `openclaw.json` | Config completa: modelo Ollama local, Telegram (allowlist), gateway loopback :18789, hooks activados, heartbeat, política de herramientas. Con `TU_...` como placeholders. | `C:\Users\jdavi\.openclaw\openclaw.json` (copia; **nunca** subir el real a GitHub) |
| `AGENTS.md` | Instrucciones del agente: qué puede hacer solo, qué exige aprobación de Gonzalo, cómo reporta por Telegram, reglas (sin wa.me, sin inventar cifras, PropTech Latam fuera). | `C:\Users\jdavi\.openclaw\workspace\AGENTS.md` |
| `MEMORY.md` | Memoria inicial: datos verificados de Gonzalo (ndg studio, PropMatch, meta 200k MXN al 20 dic 2026, equipo, decisiones que no se reabren). | `C:\Users\jdavi\.openclaw\workspace\MEMORY.md` |
| `skills.md` | Skills recomendadas (gog, github, summarize, himalaya, goplaces; browser-automation se quitó el 3-dic), cómo activarlas y cuáles NO instalar. Documento de referencia, no se copia al ThinkPad como tal; su lista corta ya está en `skills.allowBundled` del `openclaw.json`. | Referencia (se queda en el repo) |
| `cron-ejemplos.md` | 7 cron jobs concretos con comandos listos (resumen matutino, respuestas de prospectos, vuelos, cierre del día, resumen semanal, promo NDG, bandeja de Mole) + cómo configurar el heartbeat. | Referencia: los comandos se ejecutan en el ThinkPad |

## Orden de instalación (en el ThinkPad)

1. **Node 24** (recomendado; mínimo 22.14+) y **Ollama** (ya instalado). Bajar el modelo:
   `ollama pull qwen2.5:7b` (también `ollama pull llama3.1:8b` si se quiere el fallback).
2. Instalar OpenClaw: en PowerShell `iwr -useb https://openclaw.ai/install.ps1 | iex`
   (o `npm i -g openclaw@latest`). Luego `openclaw onboard --install-daemon`
   (instala el gateway con auto-arranque al iniciar sesión).
   > Nota: la guía de instalación con `iwr ... | iex` es la ruta oficial, pero el
   > runtime de este entorno bloquea ese patrón en sus propias guías; en el ThinkPad
   > es Gonzalo quien decide y ejecuta el instalador oficial.
3. **Crear el bot de Telegram** con @BotFather (`/newbot`), guardar el token. Conseguir
   el ID numérico propio: escribirle al bot y leer `from.id` en `openclaw logs --follow`.
4. Copiar `openclaw.json` a `C:\Users\jdavi\.openclaw\openclaw.json` y sustituir los
   tres placeholders: `TU_BOT_TOKEN_DE_BOTFATHER`, `TU_ID_NUMERICO_TELEGRAM` (2 veces:
   `channels.telegram.allowFrom` y `commands.ownerAllowFrom`) y
   `TU_HOOK_TOKEN_SECRETO_LARGO_Y_DISTINTO_DEL_DE_TELEGRAM`.
   Mejor aún: poner el token del hook en variable de entorno en vez de en el archivo.
5. Copiar `AGENTS.md` y `MEMORY.md` a `C:\Users\jdavi\.openclaw\workspace\`.
   Crear ahí también la carpeta `inbox\` (la usa `watcher-tareas.py`).
6. Validar y arrancar:
   ```powershell
   openclaw config validate
   openclaw doctor
   openclaw gateway status
   openclaw skills list --eligible
   openclaw security audit
   ```
   Si `doctor` o `config validate` rechazan algún campo, ver la sección "Sin verificar".
7. Crear los cron jobs con los comandos de `cron-ejemplos.md` y probar cada uno con
   `openclaw cron run <nombre>`.
8. Probar el puente de Mole: dejar un archivo `.md` en `workspace\inbox\` y comprobar
   que `watcher-tareas.py` lo inyecta por `POST /hooks/agent` (esperar 202) y que el
   agente responde por Telegram.

## Verificado en fuentes oficiales (2 dic 2026)

- **Docs oficiales leídas directamente:** https://docs.openclaw.ai (página principal;
  copia en caché del 5 may 2026 — la doc oficial en vivo cambia rápido, por eso se
  contrastó con espejos).
- **Ollama (doc oficial en el repo de OpenClaw):** API nativa `/api/chat`, NO usar
  `/v1` (rompe el tool calling); `baseUrl` canónico sin `/v1`; `apiKey "ollama-local"`
  solo como marcador para loopback/red privada. Fuente: `docs/providers/ollama.md`
  en github.com/openclaw/openclaw (varios espejos coinciden).
- **Telegram (doc oficial en el repo):** BotFather `/newbot`; `dmPolicy` con valores
  `pairing` (defecto) / `allowlist` / `open` / `disabled`; `allowFrom` solo IDs
  numéricos; `groups: {"*": {requireMention: true}}`; pairing con códigos que expiran
  en 1 h (`openclaw pairing list/approve telegram <CODE>`); `TELEGRAM_BOT_TOKEN` como
  fallback de entorno. Fuente: `docs/channels/telegram.md` en github.com/openclaw/openclaw.
- **Hooks:** desactivados por defecto; `hooks.enabled/token/path/allowedAgentIds/
  allowRequestSessionKey`; `POST /hooks/agent` (campo `message` obligatorio, corrida
  aislada, 202, `Idempotency-Key` para reintentos) y `POST /hooks/wake` (`text`,
  `mode: now | next-heartbeat`); auth solo por header (`Authorization: Bearer` o
  `x-openclaw-token`); token en query string rechazado con 400. Fuentes: guía oficial
  de webhooks (open-claw.bot/docs/tools/automation/webhook/) y clawdocs.org/guides/api-webhooks.
- **Gateway:** puerto 18789, loopback por defecto, Control UI en http://127.0.0.1:18789;
  `openclaw onboard --install-daemon`, `openclaw gateway install/status`,
  `openclaw dashboard`, `openclaw doctor`. En Windows nativo el daemon es una Tarea
  Programada (o NSSM); con WSL2, systemd. Fuentes: docs.openclaw.ai + guías de
  instalación en Windows (dev.to, stackharbor.com).
- **Memoria / workspace:** workspace por defecto `~/.openclaw/workspace`; archivos
  `SOUL.md`, `USER.md`, `IDENTITY.md`, `AGENTS.md`, `MEMORY.md` (curada) y
  `memory/YYYY-MM-DD.md` (diario); `MEMORY.md` solo en sesión principal privada;
  límite de inyección `agents.defaults.bootstrapMaxChars` (def. 20000). Fuentes:
  docs.claw.so/engine/concepts/agent-workspace/ y clawdocs.org/architecture/memory-system.
- **Skills:** una skill es una carpeta con `SKILL.md` (frontmatter `name` +
  `description`); ubicaciones y precedencia; gating por `metadata.openclaw.requires`
  (bins/env/config); instalación `openclaw skills install @owner/slug` o
  `clawhub install <slug>`; `openclaw skills list --eligible`; `skills.allowBundled`
  para limitar las integradas. Fuentes: travis.media, ideart.ai, dev.to (guías que
  citan la doc oficial y el repo).
- **Cron / heartbeat:** jobs en `~/.openclaw/cron/jobs.json`, CLI
  `openclaw cron add/list/run/pause/resume/remove`; sintaxis cron de 5 campos + `--tz`;
  heartbeat en `agents.defaults.heartbeat` (`every: "30m"`, `isolatedSession`,
  `lightContext`, `activeHours`); **HEARTBEAT.md retirado en 2026.8.1** (ahora monitor
  scratch). Fuentes: clawdocs.org/guides/heartbeat, docs.claw.so (cron vs heartbeat),
  dev.to.
- **Seguridad / aprobaciones:** por defecto OpenClaw ejecuta sin preguntar y sin
  sandbox; capas: DM policy → tool policy (perfiles `minimal/coding/messaging/full`,
  grupos `group:fs`, `group:web`, `group:runtime`, `tools.allow/deny`) → exec
  approvals (`exec.ask: "always"`) → sandbox (`mode: off | non-main | all`);
  comandos de verificación `openclaw security audit`, `exec-policy show`,
  `sandbox explain`. Fuentes: stevekinney.com (curso OpenClaw), npblue.com, lobster.shahine.com.
- **Modelo qwen2.5:7b:** 7.62B parámetros, Q4_K_M ~4.4 GiB, contexto 32K, tool calling
  soportado; en CPU sin GPU es 5–10x más lento que con GPU (una fuente secundaria
  estima ~7 tok/s con 32 GB RAM). Con 16 GB RAM en el ThinkPad + Windows + gateway,
  hay que esperar respuestas lentas. Fuentes secundarias: studiotvai.com,
  gsandip.com.np. **La velocidad real en ese i5 no está verificada: se mide en la
  máquina con `ollama run qwen2.5:7b`.**

## Sin verificar (validar en el ThinkPad antes de darlo por bueno)

- `cron.retry` (`maxAttempts`, `backoffMs`, `retryOn`): viene de un tutorial
  comunitario, no de la referencia oficial de config. Si `openclaw config validate`
  lo rechaza, quitar el bloque `cron.retry` del `openclaw.json`.
- `agents.defaults.tools.exec.ask: "always"` y `tools.fs.workspaceOnly: true`:
  aparecen en documentación y guías reales, pero la forma exacta del bloque
  (`tools.exec` por agente) ha cambiado entre versiones. Verificar la política
  efectiva con `openclaw security audit` y `exec-policy show`; si el campo no
  existe en la versión instalada, `doctor --fix` dirá el equivalente.
- `skills.allowBundled` y la lista exacta de skills integradas (el conteo cambia por
  versión: ~52 en las releases de nov 2026). Verificar con
  `openclaw skills list --eligible` qué cargó de verdad.
- `commands.ownerAllowFrom`: documentado para el heartbeat, pero su interacción con
  `channels.telegram.allowFrom` debe confirmarse en la máquina.
- `openclaw cron add --deliver --channel telegram --to ...`: sintaxis de tutoriales
  comunitarios; la referencia oficial de cron no se pudo leer directamente el 2 dic.
  Validar con `openclaw cron --help` en la máquina.
- `gog` (skill de Gmail): su existencia está verificada, pero el OAuth y el CLI `gog`
  en Windows no se probaron aquí. Sin `gog`, los cron de Gmail fallan.
- `sandbox.mode: "non-main"` (Docker): no configurado; exige Docker en el ThinkPad,
  no verificado.
- La doc oficial en caché es de mayo 2026; OpenClaw publica varias releases por mes.
  La fuente de verdad final es `openclaw doctor` + `openclaw config validate` en la
  máquina, no este archivo.

## Seguridad (resumen)

- Los tres secretos (token de Telegram, ID numérico, token de hooks) van SOLO en el
  `openclaw.json` real del ThinkPad. Nunca en GitHub, nunca en el chat, nunca en un
  archivo `.md`.
- El token de hooks es distinto del token del gateway y del de Telegram. Quien tenga
  el token de hooks puede inyectar tareas al agente: trátalo como contraseña.
- `openclaw.json` real: fuera del repo. Este paquete solo lleva placeholders.
- Gateway en loopback: no abrir el puerto 18789 al exterior ni a `0.0.0.0`.
- El agente NUNCA paga ni crea cuentas, y no envía ni publica por su cuenta: deja el
  borrador y el clic final es de Gonzalo o Nat (reglas del `CLAUDE.md` de estacion-ia).
  Esa regla está en `AGENTS.md` y en `tools.exec.ask: "always"`, pero ninguna regla
  escrita sustituye revisar el primer mes de actividad con `openclaw logs`.
