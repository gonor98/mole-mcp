# Arquitectura — Agentes gratis de Gonzalo (ThinkPad como hub)

**Fecha:** 2 dic 2026. **Meta:** que Gonzalo controle sus agentes (OpenClaw, Hermes y su mundo AI World) desde el iPhone y Telegram, sin pagar suscripción mensual, y que Mole les dé órdenes desde este chat.

## La idea en una frase

El ThinkPad es el cerebro y el servidor: ahí corren los modelos locales gratis (Ollama), OpenClaw y Hermes. El iPhone solo es el control remoto: entra por Telegram o por una PWA (app web instalable, gratis) a través de Tailscale, una red privada entre sus dos dispositivos. Mole no toca el ThinkPad directamente: le deja las tareas escritas en el repo estacion-ia y un vigilante local se las entrega a OpenClaw.

## Diagrama

```
                         ┌─────────────────────────────────┐
                         │  THINKPAD (Windows, jdavi)      │
                         │  = HUB. Debe estar encendido.   │
                         │                                 │
                         │  Ollama :11434 ── qwen2.5:7b    │
                         │    (modelo local, $0, sin API)  │
                         │         ▲            ▲            │
                         │  OpenClaw gateway :18789         │
                         │    (Telegram + cron + hooks)     │
                         │  Hermes gateway + dashboard :9119│
                         │    (Local Models, SalesPilot)    │
                         │         ▲                         │
                         │  n8n (ya instalado)              │
                         │  watcher-tareas.py (inbox local) │
                         │  sync-tareas.ps1 (git pull)      │
                         └──────▲───────────────▲──────────┘
                                │ Tailscale     │ git (GitHub)
                                │ (red privada) │
                 ┌──────────────┘               │
                 │                              │
        ┌────────┴────────┐            ┌─────────┴──────────┐
        │ iPhone 17 Pro   │            │  Mole (este chat)  │
        │                 │            │                    │
        │ • Telegram → bot│            │  Escribe tareas en │
        │   OpenClaw/Hermes│           │  estacion-ia       │
        │ • PWA "Mis      │            │  Cerebro-IA/tareas │
        │   Agentes" →    │            │  (con tu aprobación│
        │   Ollama/OpenClaw│           │   por cada envío)  │
        └─────────────────┘            └────────────────────┘

        AI World = Cerebro-IA/mundo-ia.html (panel estático en
        estacion-ia, "AI World · Grupo Acuña"). No es un programa
        aparte: es el mapa de los agentes (agents.json). Los agentes
        de ese mapa se ejecutan en el ThinkPad con OpenClaw/Hermes/
        Claude Code, no dentro de la página.
```

## Componentes

| Pieza | Dónde corre | Costo | Estado |
|---|---|---|---|
| Ollama + qwen2.5:7b (modelo local) | ThinkPad | $0 | Ya instalado; falta bajar el modelo y probar |
| OpenClaw (gateway, Telegram, cron, hooks) | ThinkPad | $0 (MIT) | No instalado; guía en `guia-thinkpad.md` |
| Hermes Agent v0.23.5 (Local Models, SalesPilot) | ThinkPad | $0 (MIT) | No instalado; guía entregada 30 nov + `guia-thinkpad.md` |
| n8n (puente local HTTP) | ThinkPad | $0 | Ya instalado |
| Tailscale (red privada iPhone ↔ ThinkPad) | Ambos | $0 plan Personal* | No instalado; ver nota abajo |
| PWA "Mis Agentes" | iPhone (Safari) | $0 | Construida aquí: `pwa/` |
| Telegram (bot de OpenClaw/Hermes) | iPhone | $0 | Falta crear el bot con BotFather |
| mole-mcp (lectura de estacion-ia para los agentes, MCP `mole`) | Laptop, modo local (`ESTACION_LOCAL_PATH`) | $0 | v0.2.0 (3-dic); conexión en `docs/connect-hermes-openclaw.md` |
| watcher-tareas.py + sync-tareas.ps1 | ThinkPad | $0 | Construidos aquí |
| AI World (panel) | estacion-ia (web) | $0 | Existe: `Cerebro-IA/mundo-ia.html` |

\* Tailscale plan Personal gratuito: las fuentes secundarias consultadas el 2 dic 2026 coinciden en 6 usuarios y dispositivos ilimitados desde el cambio del 8 abr 2026 (antes 3 usuarios / 100 dispositivos). La página oficial de precios no se pudo leer directamente ese día (403 en el fetch), así que **re-verifica en tailscale.com/pricing antes de decidir**. Regístrate con tu Gmail personal, no con un dominio propio/empresarial.

## Flujos (cómo se usa cada día)

1. **Gonzalo → agente por Telegram.** Abre el chat del bot y escribe en lenguaje natural. El gateway de OpenClaw (o Hermes) responde con el modelo local. Funciona desde cualquier lugar con internet, siempre que el ThinkPad esté encendido.
2. **Gonzalo → agente por la PWA.** Abre "Mis Agentes" en el iPhone, elige el agente (Ollama local, OpenClaw o Hermes) y chatea. La PWA habla por Tailscale con el ThinkPad. Sin Tailscale solo funciona en la misma Wi-Fi.
3. **Gonzalo → Mole → agente.** Gonzalo escribe aquí en el chat. Mole prepara la tarea y, con su aprobación, la deja como archivo en `estacion-ia/Cerebro-IA/tareas/`. El ThinkPad la baja con `sync-tareas.ps1` (cada 15 min) y `watcher-tareas.py` se la inyecta a OpenClaw por su webhook local. El resultado vuelve por Telegram (o Mole lo reporta aquí). Detalle completo en `como-mole-da-ordenes.md`.
4. **AI World (panel).** Es el mapa, no el motor: `mundo-ia.html` muestra los agentes y negocios del holding. Cuando un agente de ese mapa tiene que hacer algo real, la tarea va al ThinkPad (flujos 1–3).

## Tabla de costos reales

| Concepto | Ruta $0 (esta arquitectura) | Lo que costaría la alternativa |
|---|---|---|
| Cerebro del agente | Ollama local, qwen2.5:7b — $0 | Usar API de Claude/OpenAI: se paga por uso, no es $0 |
| Agente (OpenClaw / Hermes) | Software MIT — $0 | No hay versión de pago obligatoria; ambos son open source |
| App de iPhone | PWA instalable — $0 | App nativa en App Store/TestFlight: membresía Apple Developer **$99/año** (verificado en developer.apple.com) + Mac con Xcode |
| Red privada iPhone ↔ ThinkPad | Tailscale plan Personal — $0* | Plan Standard de Tailscale: $8/usuario/mes (según fuentes secundarias, verificar) |
| Mensajería | Telegram — $0 | — |
| Notificaciones | Telegram (el bot te escribe) — $0 | Push de PWA: gratis en iOS 16.4+ sin Developer, pero exige un servidor de push; Telegram ya lo resuelve |
| **Total mensual recurrente** | **$0** | — |

Costos que NO son $0 aunque el software lo sea: la electricidad del ThinkPad encendido, y el tiempo de Gonzalo instalando y manteniendo esto. Si la meta es $200,000 MXN antes del 20 dic, el setup compite con el tiempo de vender: primero Telegram + un modelo local, lo demás después.

## Lo que Mole NO puede hacer hoy (honesto)

- **Mole no puede tocar el ThinkPad directamente.** No hay Remote Control de Claude Code activado, esta VM no está en la tailnet de Gonzalo, y no hay acceso SSH ni escritorio remoto. Todo lo que Mole prepara llega al ThinkPad por GitHub (archivos de tareas) o por lo que Gonzalo copie a Telegram.
- **Mole no puede aprobar envíos por Hermes/OpenClaw.** SalesPilot y Cash Desk exigen aprobación humana por diseño. Mole prepara borradores; Gonzalo aprueba en su máquina.
- **Mole no puede crear cuentas a nombre de Gonzalo** (Telegram, Tailscale, Apple, GitHub) ni manejar sus contraseñas, 2FA o tokens. Cada token se crea en su dispositivo y nunca se comparte en el chat.
- **El modelo local no rinde como Claude.** Un 7–8B en CPU sirve para clasificar, resumir, redactar y tareas cortas. Razonamiento largo, código complejo y cadenas de muchas herramientas fallan con frecuencia. Para lo que paga, el modelo local es apoyo, no sustituto.
- **Si el ThinkPad se apaga o se suspende, todo se apaga.** Telegram no responde, los cron no corren y la PWA no conecta. No hay "siempre activo" gratis sin dejar la máquina encendida.

## Pasos que SOLO Gonzalo puede hacer (resumen; el detalle está en `guia-thinkpad.md`)

1. En el ThinkPad: verificar RAM/GPU, bajar el modelo Ollama, instalar OpenClaw y Hermes, crear el bot de Telegram con BotFather y poner su ID en la allowlist.
2. Instalar Tailscale en ThinkPad y iPhone con la misma cuenta (Gmail personal).
3. Servir la PWA en el ThinkPad y añadirla a la pantalla de inicio del iPhone desde Safari.
4. Dejar el ThinkPad encendido con los gateways corriendo (o aceptar que solo responde cuando está despierto).
5. Activar Claude Code Remote Control cuando quiera dirigir sesiones locales desde el teléfono (opcional; le da control a ÉL, no a Mole).

## Pendientes (no bloquean el arranque)

- **SignalDesk:** no se encontró ficha oficial en el Marketplace de Hermes. No instalarlo por nombre hasta encontrar su repo o ficha.
- **Tailscale:** re-verificar el plan gratuito en la página oficial (no se pudo leer el 2 dic).
- **Hermes — pestaña Chat del dashboard:** en Windows nativo no funciona (necesita WSL2). El resto del dashboard sí.
- **OpenClaw — versión de Node:** la documentación en caché dice Node 24 o 22.14+; las notas recientes exigen 24.16+ o 26.1+. Verificar en la máquina con `node -v` y `openclaw doctor`.
- **Velocidad real del modelo local en ese i5:** no hay cifra oficial; se mide en la máquina con `ollama run`.
- **Claude Code Remote Control:** sin activar; cuando Gonzalo lo active, él podrá dirigir sesiones desde el teléfono.
