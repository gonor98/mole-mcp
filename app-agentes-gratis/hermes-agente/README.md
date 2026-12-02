# Hermes Agent — configuración autónoma (ThinkPad de Gonzalo)

**Fecha:** 2 dic 2026 · **Hermes Agent v0.23.5** (Nous Research, licencia MIT)
**Máquina:** ThinkPad Windows 10/11, usuario `jdavi`, i5, 16 GB RAM · **Control:** iPhone 17 Pro Max por Telegram
**Objetivo:** Hermes como agente autónomo gratis, siempre que el ThinkPad esté encendido, hablándole por Telegram, con Local Models (sin API de pago) y con SalesPilot + Cash Desk como escritorios de ventas y cobranza con aprobación humana obligatoria.

> ⚠️ **Seguridad ante todo:** este paquete NO contiene ningún token, clave ni contraseña real. Todos los valores secretos aparecen como `<PLACEHOLDER>`. Los secretos se crean y se guardan solo en el ThinkPad (en `~/.hermes/.env` o el almacén de secretos de Hermes), nunca en el chat, nunca en GitHub, nunca en estos archivos.

## Archivos de este paquete

| Archivo | Qué es | Dónde va / cómo se usa |
|---|---|---|
| `README.md` | Este archivo: mapa, orden de instalación, fuentes y qué NO instalar | Aquí (staging); léelo primero en el ThinkPad |
| `config-ejemplo.md` | Gateway + Telegram (placeholders), Local Models, API Server, ACP y `hermes send` | Copiar los bloques a mano en el ThinkPad: `~/.hermes/.env` y `~/.hermes/config.yaml` (ver nota de rutas Windows abajo) |
| `rutinas.md` | Rutinas/cron listas para crear: resumen matutino, seguimiento de prospectos ndg, recordatorio de la meta 200k, brief de cobranza | Se crean con `hermes cron create` o en el panel Routines de Bot Mode (Desktop) |
| `salespilot.md` | Cómo opera SalesPilot: tope de 5 emails/día, aprobación obligatoria, qué redacta y qué nunca envía solo | Referencia al instalar y usar el plugin |
| `limites.md` | Límites honestos: qué NO puede hacer Hermes solo, qué exige aprobación de Gonzalo, qué pasa si el ThinkPad se apaga | Léelo antes de prometerle nada a nadie |

## Orden de instalación (en el ThinkPad)

1. **Instalar Hermes** (PowerShell, instalador oficial):
   - Abrir la página oficial de instalación y seguir el instalador de Windows. La ruta nativa documentada en fuentes secundarias es el one-liner de PowerShell del instalador oficial; en esta investigación no se re-verificó el comando exacto contra la página oficial de instalación, así que cópialo de `hermes-agent.nousresearch.com` (sección de instalación), no de memoria.
   - Verificar: `hermes --version` y `hermes doctor`.
2. **Elegir el modelo local** — ver `config-ejemplo.md` § Local Models: *Settings → Providers → Local Models → Install runtime → Download → Use*. En este ThinkPad (i5, 16 GB, sin GPU dedicada documentada) espera que los modelos salgan en **ámbar** (*Uses system RAM*, más lento) y no en verde. Empieza por el modelo pequeño que Hermes marque con ★.
3. **Configurar el gateway y Telegram** — ver `config-ejemplo.md` § Gateway: crear el bot con `@BotFather`, obtener tu ID numérico con `@userinfobot`, correr `hermes gateway setup` y arrancar con `hermes gateway`. Probar con un mensaje al bot.
4. **Dejar el gateway corriendo** — ver `config-ejemplo.md` § "Que siga corriendo" y `limites.md`: la forma de servicio en Windows **no está documentada en las páginas oficiales consultadas** (solo Linux/systemd y macOS/launchd). Hay que verificarlo en la máquina; mientras tanto, el gateway corre en primer plano o al iniciar sesión.
5. **Instalar SalesPilot** — ver `salespilot.md` (requiere Hermes ≥ 0.23.0; con v0.23.5 cumple).
6. **Instalar Cash Desk** — ver `config-ejemplo.md` § Cash Desk y `limites.md` (requiere Hermes ≥ 0.22.6; con v0.23.5 cumple). Probar primero con los datos de demostración incluidos.
7. **Crear las rutinas** — ver `rutinas.md`: crear una, probar con `hermes cron run <id>`, y solo después crear las demás.

## Rutas en Windows (nota importante)

La documentación oficial escribe las rutas en forma Unix (`~/.hermes/.env`, `~/.hermes/config.yaml`, `~/.hermes/cron/output/`). En Windows nativo, el directorio de Hermes es `%LOCALAPPDATA%\hermes` según fuentes secundarias; la variable `HERMES_HOME` manda si está definida. **Verifica en la máquina** con:

```powershell
hermes config get model.provider
echo $env:HERMES_HOME
```

y usa la ruta real que te devuelva. En WSL2 las rutas son las Unix (`~/.hermes`). La instalación nativa y la de WSL2 son **separadas**: cada una tiene su propia configuración, claves y sesiones. Este paquete asume **Windows nativo** (la ruta recomendada en la guía Hermes del 30 nov), no WSL2.

## Qué NO instalar

| No instalar | Motivo |
|---|---|
| **SignalDesk** | **NO verificado.** Búsqueda en el Marketplace oficial de Hermes el 2 dic 2026: sin resultados. No existe ficha oficial. No instalarlo por nombre, ni desde un repo desconocido, hasta encontrar su repo o su ficha en el Marketplace. |
| Cualquier plugin fuera del Marketplace oficial o de un repo con autor identificable | Los plugins de Hermes corren con los permisos del usuario; un plugin desconocido es código arbitrario en tu máquina. |
| `GATEWAY_ALLOW_ALL_USERS=true` | No es un plugin, es una variable: **jamás** activarla. Cualquiera que encuentre el bot podría manejar tu agente y tu terminal. La documentación oficial lo prohíbe expresamente en un bot con acceso a terminal. |

## Qué SÍ está verificado (resumen)

- **Gateway:** un solo proceso en segundo plano; conecta 20+ plataformas; Telegram con voz, imágenes, archivos, hilos, indicador de escritura y streaming (sin reacciones). Deniega por defecto a quien no esté en allowlist o emparejado por DM.
- **Local Models:** llama.cpp gestionado por Hermes; sin API key; catálogo con semáforo verde/ámbar/rojo según tu hardware; nunca ofrece builds por debajo de 4-bit.
- **API Server:** HTTP compatible con OpenAI en `http://127.0.0.1:8642` (puerto por defecto), con `API_SERVER_KEY` como bearer token. Es la vía recomendada para que un programa local (por ejemplo el watcher de Mole) le inyecte tareas.
- **ACP:** `hermes acp` sirve JSON-RPC por stdio (para editores IDE, no por HTTP).
- **Cron / Routines:** el programador lo ejecuta el gateway (tick cada 60 s); las rutinas de Bot Mode son jobs de cron con nombre `[bot:<nombre>] <rutina>`; soportan zona horaria por job (`--timezone America/Mexico_City`).
- **SalesPilot:** v1.1, ≥ 0.23.0, tope de **5 emails/día por marca**, mismo destinatario no más de 1 vez cada 7 días, envío solo vía `/salespilot-send` tras aprobación en el chat. Nada se envía solo.
- **Cash Desk:** ≥ 0.22.6, solo lee CSVs que tú le das, nunca conecta con tu banco ni tu contabilidad, nunca envía solo; por defecto guarda el recordatorio aprobado como archivo `.eml`.
- **Permisos:** `approvals.mode` (`smart` por defecto, `manual`, `off`); los cron niegan comandos peligrosos por defecto (`cron_mode: deny`); hay una lista de bloqueo dura que ni el modo YOLO puede saltar; `write_file`/`patch` no pueden tocar `.env`, `auth.json`, `~/.ssh/` ni datos de emparejamiento.

El detalle, con la sintaxis exacta, está en cada archivo.

## Fuentes oficiales consultadas (2 dic 2026)

- Messaging Gateway — https://hermes-agent.nousresearch.com/docs/user-guide/messaging
- Tutorial: Team Telegram Assistant — https://hermes-agent.nousresearch.com/docs/guides/team-telegram-assistant
- Local Models — https://hermes-agent.nousresearch.com/docs/user-guide/local-models
- API Server — https://hermes-agent.nousresearch.com/docs/user-guide/features/api-server
- Programmatic Integration (ACP / TUI gateway / API server) — https://github.com/NousResearch/hermes-agent/blob/main/website/docs/developer-guide/programmatic-integration.md
- Scheduled Tasks (Cron) — https://hermes-agent.nousresearch.com/docs/user-guide/features/cron
- Automate Anything with Cron — https://hermes-agent.nousresearch.com/docs/guides/automate-with-cron
- Tutorial: Daily Briefing Bot — https://hermes-agent.nousresearch.com/docs/guides/daily-briefing-bot
- Bot Mode — https://hermes-agent.nousresearch.com/docs/user-guide/bot-mode
- Security — https://hermes-agent.nousresearch.com/docs/user-guide/security
- Running Hermes on a Personal or Work Machine — https://hermes-agent.nousresearch.com/docs/guides/secure-hermes-on-a-work-machine
- CLI Commands Reference — https://hermes-agent.nousresearch.com/docs/reference/cli-commands
- SalesPilot (Marketplace) — https://hermes-agent.nousresearch.com/marketplace/hermes-salespilot
- Cash Desk (Marketplace) — https://hermes-agent.nousresearch.com/marketplace/cash-desk
- Web Dashboard (Chat tab / WSL2) — copia oficial en https://github.com/markwang2658/hermes-windows-native/blob/HEAD/hermes-agent/website/docs/user-guide/features/web-dashboard.md (la página oficial del dashboard no se abrió directamente en esta investigación; el dato del banner WSL2 viene de esa copia y de fuentes secundarias coincidentes)

Fuentes secundarias usadas solo donde se indica (instalación nativa en Windows, requisitos de RAM/Ollama): https://everpod.ai/guides/hermes-agent-windows y https://readyhermes.com/hermes-agent-system-requirements.

## Qué quedó sin verificar (ver `limites.md`)

- La forma oficial de dejar el gateway como servicio/tarea al iniciar sesión en **Windows nativo** (la documentación oficial solo lista Linux y macOS).
- El comando exacto del instalador de Windows en la página oficial (no se releyó en esta pasada; usar la página oficial, no este archivo).
- La velocidad real (tokens/segundo) de un modelo local en este i5 con 16 GB: no hay cifra oficial; se mide en la máquina.
- El catálogo exacto de modelos locales que Hermes v0.23.5 muestra en verde/ámbar/rojo en este ThinkPad: depende del hardware detectado; se ve en *Settings → Providers → Local Models*.
- Que Cash Desk redacte recordatorios en español: su `default_language` documentado admite solo `en` o `cs`.
