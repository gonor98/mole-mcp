# Guía de setup — ThinkPad como hub de agentes gratis

**Para:** Gonzalo Acuña Nava. **Máquina:** ThinkPad Windows, usuario `jdavi`, i5, 16 GB RAM, Ollama y n8n ya instalados. **Tiempo estimado:** 2–3 horas repartidas en dos días (las descargas de modelos tardan). **Regla de seguridad:** ningún token, contraseña, código 2FA o API key se comparte en el chat ni se sube a GitHub. Todo va en archivos locales de tu máquina.

## Fase 0 — Revisa tu hardware (10 minutos)

El modelo local vive en tu máquina. Antes de descargar nada:

1. Abre el **Administrador de tareas** (Ctrl + Shift + Esc) → **Rendimiento**.
2. Anota **Memoria** (GB totales) y **GPU** (nombre y memoria de video dedicada).
3. Revisa espacio libre en disco: un modelo 7B ocupa ~5 GB; Hermes + OpenClaw + modelos, reserva al menos 20 GB libres.

Con 16 GB de RAM: un solo modelo 7–8B a la vez, contexto moderado. No esperes modelos de 27–35B: la documentación de Hermes dimensiona por memoria de GPU, y en un i5 con gráfica integrada los 16 GB son RAM compartida, no VRAM dedicada.

## Fase 1 — Ollama + modelo local (30–60 minutos)

Ollama ya está instalado. Verifica y baja el modelo:

```powershell
ollama list
curl http://127.0.0.1:11434/api/tags
```

Si el daemon no responde, arranca Ollama desde el menú de inicio (queda como servicio en segundo plano).

**Modelo recomendado para empezar: `qwen2.5:7b`** (~4.7 GB, con soporte de herramientas, contexto 128K, buen español). Alternativa: `llama3.1:8b` (~4.9 GB). Para código simple: `qwen2.5-coder:7b`.

```powershell
ollama pull qwen2.5:7b
ollama run qwen2.5:7b "Hola, responde en español: ¿qué puedes hacer por mí?"
```

Prueba de aceptación: responde en español sin pedir ninguna API key. Si va muy lento en frío es normal en CPU (pocos tokens por segundo); la primera carga tarda, las siguientes son más rápidas. No bajes el tag Q8 ni FP16 (duplican o triplican el peso; en 16 GB no convienen).

**Para que el iPhone lo alcance por Tailscale (fase 4),** Ollama debe escuchar en la IP de Tailscale, no solo en local. Cuando tengas Tailscale, ajusta la variable de entorno (ver fase 4). Por ahora déjalo en local.

## Fase 2 — OpenClaw + Telegram (1 hora)

### 2.1 Instalar OpenClaw

Abre la página oficial de instalación de OpenClaw (docs.openclaw.ai/install) y ejecuta en PowerShell el instalador que ahí se publica. El instalador detecta el SO, instala Node si falta y lanza el onboarding. Alternativa por npm: `npm install -g openclaw@latest` y luego `openclaw onboard --install-daemon`.

Verifica versión de Node antes: las docs en caché dicen Node 24 o 22.14+, las notas recientes exigen 24.16+ o 26.1+. Comprueba en tu máquina:

```powershell
node -v
openclaw --version
openclaw doctor
```

En el onboarding elige **Ollama → Local only** (base URL por defecto `http://127.0.0.1:11434`) y el modelo `qwen2.5:7b`.

La configuración vive en `C:\Users\jdavi\.openclaw\openclaw.json`. Hay un ejemplo listo para adaptar en `openclaw.json.ejemplo` (misma carpeta que esta guía): cópialo y sustituye solo los placeholders.

### 2.2 Crear el bot de Telegram con BotFather (gratis)

1. En Telegram, abre el chat con **@BotFather** (verifica que el handle sea exactamente ese; hay impostores).
2. Envía `/newbot`, dale un nombre visible y un username terminado en `bot`.
3. BotFather te devuelve el **token** (algo como `123456789:AAF...`). Es la llave completa del bot: quien lo tenga puede usarlo hasta que lo revoques con `/revoke`. Guárdalo solo en tu máquina, nunca en el chat.
4. Averigua tu **ID numérico de Telegram**: envía un DM a tu bot y lee el `from.id` en `openclaw logs --follow`, o consulta el método getUpdates de la API de Telegram con tu token y busca `from.id`. (No uses bots de terceros para esto.)

### 2.3 Conectar Telegram a OpenClaw (allowlist: solo tú)

```powershell
openclaw channels add --channel telegram --token <TU_TOKEN>
```

O edita `openclaw.json` (ver el ejemplo): `channels.telegram.dmPolicy: "allowlist"` y tu ID numérico en `channels.telegram.allowFrom`. **No uses `open` ni `allowFrom: ["*"]`:** cualquiera que encuentre el bot podría comandarlo.

Arranca el gateway y aprueba tu primer DM:

```powershell
openclaw gateway
openclaw pairing list telegram
openclaw pairing approve telegram <CODIGO>
```

Los códigos de pairing expiran en 1 hora. Prueba: escríbele al bot en Telegram y pide algo corto ("resúmeme esto en 3 líneas: ..."). Si responde con el modelo local, el canal funciona.

### 2.4 Habilitar el webhook para que Mole te deje tareas (opcional, fase avanzada)

En `openclaw.json`, añade un hook con un token secreto dedicado (distinto del token del gateway; invéntalo largo, guárdalo solo en tu máquina):

```json
{ "hooks": { "enabled": true, "token": "TU_HOOK_TOKEN_SECRETO", "path": "/hooks" } }
```

Esto activa `POST /hooks/agent` en `http://127.0.0.1:18789/hooks/agent`. Lo usa `watcher-tareas.py` (ver `como-mole-da-ordenes.md`). El gateway escucha solo en loopback por defecto: nadie desde internet puede llegar a él.

### 2.5 Arranque automático

```powershell
openclaw gateway install
```

En Windows nativo queda como Scheduled Task al iniciar sesión. Comprueba que tras reiniciar el portátil el gateway vuelve solo con `openclaw gateway status`.

## Fase 3 — Hermes (1 hora, puede ser al día siguiente)

Guía completa ya entregada el 30 nov: `../guia-hermes-thinkpad/guia-hermes-thinkpad.pdf`. Resumen verificado el 2 dic 2026. Instalación: abre la página oficial de instalación de Hermes Agent (hermes-agent.nousresearch.com, sección de instalación) y ejecuta en PowerShell el instalador que ahí se publica. Luego:

```powershell
hermes --version
hermes setup
hermes update
```

- **Local Models (cerebro gratis):** Ajustes → Proveedores → Local Models → Install runtime → elige un modelo **en verde** → Download → Use. Sin API key y sin internet después de la descarga. La elección del modelo la decide el catálogo en tu máquina (marca ★ en verde); la doc oficial no nombra un modelo concreto.
- **SalesPilot (verificado en Marketplace, Hermes ≥ 0.23.0):** `hermes plugins install <git-url> --no-enable` + `hermes plugins enable hermes-salespilot --no-allow-tool-override`. Configura SMTP/IMAP en tu máquina. Tope: 5 emails/día por marca, solo envía con tu aprobación.
- **Cash Desk (verificado, Hermes ≥ 0.22.6):** `hermes plugins install FutureInvoked/cash-desk --enable`. Solo lee CSVs que le des; nunca se conecta al banco.
- **Telegram en Hermes:** `hermes gateway setup` → Telegram, añade tu user ID como usuario permitido, `hermes gateway`. (Si ya tienes el bot de OpenClaw, puedes usar el mismo bot o crear uno segundo; no compartas un mismo bot entre dos gateways a la vez.)
- **Dashboard:** `hermes dashboard` → `http://127.0.0.1:9119`. En Windows nativo la pestaña Chat no funciona (necesita WSL2); el resto sí.
- **NO instales SignalDesk por nombre:** no se encontró ficha oficial en el Marketplace de Hermes. Solo reels. Hasta encontrar su repo o ficha, queda fuera.
- **Antigravity OAuth (segundo cerebro gratis, opcional):** `npx hermes-antigravity-oauth`, luego `agy models`. Usa el plan gratis de Google Antigravity con tu login de Google; el plugin nunca lee tu token.

## Fase 4 — Tailscale: iPhone ↔ ThinkPad en red privada (30 minutos)

1. Regístrate en Tailscale con tu **Gmail personal** (no con un dominio propio como @ndg.com.mx: eso se clasifica como empresarial y entra en prueba Enterprise de 14 días).
2. Instala el cliente en el ThinkPad (descarga desde tailscale.com/download o `winget install tailscale.tailscale`) e inicia sesión con esa misma cuenta.
3. Instala la app **Tailscale** en el iPhone (App Store, gratuita) e inicia sesión con la misma cuenta. Aprueba la configuración VPN que pide iOS.
4. Comprueba que ambos aparecen en la consola de Tailscale (admin console) con IPs `100.x.y.z`. Anota la IP del ThinkPad: será tu dirección para la PWA y Ollama.
5. **Ollama por Tailscale (sin exponerlo a internet):** haz que Ollama escuche en la IP de Tailscale (no en `0.0.0.0`, que lo abriría a toda tu Wi-Fi). En Windows, variable de entorno de usuario `OLLAMA_HOST` = `100.x.y.z:11434` (tu IP de Tailscale), y reinicia Ollama. Comprueba desde el iPhone (con Tailscale activo) abriendo `http://100.x.y.z:11434/api/tags` en Safari: debe responder.
6. **PWA por HTTPS (recomendado):** para que la PWA se instale con todas sus funciones, sírvela con `tailscale serve` (HTTPS dentro de la tailnet, con certificado automático). Si la PWA va por HTTPS, Ollama también debe ir por HTTPS (otro puerto de `tailscale serve`) y con `OLLAMA_ORIGINS`; si no, Safari bloquea las llamadas. Ver `pwa/README.md`. **No uses `tailscale funnel`:** eso la expone al internet público, lo contrario de lo que se quiere.
7. Desactiva la expiración de claves de dispositivo en la consola si no quieres re-autenticar cada 180 días (opcional).

## Fase 5 — PWA "Mis Agentes" en el iPhone (15 minutos)

1. En el ThinkPad, sirve la carpeta `pwa/` (ver `pwa/README.md`).
2. En el iPhone con Tailscale activo, abre la URL en Safari.
3. **Compartir → Añadir a pantalla de inicio.** Se instala gratis, sin cuenta de Developer ni App Store.
4. Abre la app, entra a Ajustes y pon la URL del endpoint (la IP de Tailscale del ThinkPad + puerto) y el modelo. Prueba la conexión con el botón de la app.
5. Listo: chatea con el modelo local desde el iPhone.

Limitación honesta: la PWA no corre en segundo plano ni actualiza sola; las notificaciones que te lleguen serán por Telegram (el bot te escribe), que es el canal fiable para avisos.

## Fase 6 — Dejar todo encendido y funcionando

- El ThinkPad debe estar **encendido, con sesión iniciada y sin suspenderse** para que Telegram, los cron y la PWA respondan. Ajusta la energía para que no se suspenda al cerrar la tapa (o déjalo abierto enchufado).
- Tras cada reinicio: Ollama arranca solo (servicio), OpenClaw vuelve con su Scheduled Task, Hermes con `hermes gateway install`. Compruébalo una vez con un reinicio real.
- Cada mañana: abre Telegram y revisa que el bot responde. Si no responde, mira `openclaw gateway status` y `ollama list` en el ThinkPad.

## Checklist final

- [ ] RAM/GPU anotadas.
- [ ] `ollama run qwen2.5:7b` responde en español sin API key.
- [ ] OpenClaw instalado, `openclaw doctor` sin errores, gateway corriendo.
- [ ] Bot de Telegram creado, allowlist con solo tu ID, primer DM respondido.
- [ ] (Opcional) Hook `/hooks/agent` habilitado con token secreto.
- [ ] Hermes instalado y actualizado; Local Models con un modelo en verde; SalesPilot configurado.
- [ ] Tailscale en ThinkPad y iPhone, misma cuenta, IPs `100.x.y.z` visibles.
- [ ] Ollama accesible desde el iPhone por Tailscale.
- [ ] PWA instalada en pantalla de inicio y chateando con el modelo local.
- [ ] Reinicio de prueba: todo vuelve solo.
- [ ] Ningún token, contraseña o 2FA compartido en chats ni subido a GitHub.

## Problemas comunes

| Problema | Solución |
|---|---|
| `openclaw` no se reconoce en PowerShell | Cierra y abre una ventana nueva (el instalador actualiza el PATH). |
| El modelo local va lentísimo | Normal en CPU en la primera carga. Si sigue lento, baja a `qwen2.5:3b`. Cierra programas pesados. |
| OpenClaw no hace tool calling | El modelo debe reportar capacidad `tools` (`openclaw models list --provider ollama`). Prueba con `qwen2.5:7b`. |
| El bot no responde en Telegram | Gateway caído (`openclaw gateway status`), ThinkPad suspendido, o tu ID no está en la allowlist. |
| La PWA no conecta | Tailscale apagado en el iPhone o en el ThinkPad; IP mal puesta en Ajustes; Ollama no escucha en la IP de Tailscale. |
| `hermes` no se reconoce | Igual que OpenClaw: ventana nueva de PowerShell. |
| Dashboard de Hermes: pestaña Chat con banner | En Windows nativo no funciona; usa WSL2 o usa Telegram en su lugar. |
