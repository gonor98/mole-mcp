# App de agentes gratis — índice

**Proyecto pedido por Gonzalo el 1 dic 2026:** que Mole maneje sus agentes desde prompts en el chat, que funcionen y que no cuesten, con una app de iPhone suya para darles órdenes como con Claude pero gratis, y control por Telegram.

## Qué hay en esta carpeta

| Archivo | Qué es |
|---|---|
| `arquitectura.md` | El diseño completo: diagrama, componentes, costos reales ($0 vs alternativa), lo que Mole NO puede hacer y los pendientes. **Empieza aquí.** |
| `guia-thinkpad.md` | Setup paso a paso en el ThinkPad: Ollama + modelo, OpenClaw + Telegram, Hermes, Tailscale, PWA y arranque automático. Con checklist final. |
| `openclaw.json.ejemplo` | Configuración de ejemplo de OpenClaw (Telegram con allowlist + modelo local Ollama + webhook). Solo placeholders, nunca valores reales. |
| `como-mole-da-ordenes.md` | Cómo Mole les da órdenes desde el chat: el flujo por archivos de tarea en GitHub + vigilante local. |
| `watcher-tareas.py` | Vigilante local: entrega cada tarea nueva a OpenClaw por su webhook. Python estándar, sin dependencias. |
| `sync-tareas.ps1` | Baja las tareas nuevas de GitHub a la bandeja local (para tarea programada cada 15 min). |
| `tarea-ejemplo.md` | Plantilla de tarea para Mole → OpenClaw. |
| `pwa/index.html` | La app de chat "Mis Agentes" (PWA, un solo archivo, sin dependencias). |
| `pwa/manifest.json`, `pwa/sw.js`, `pwa/icon-*.png` | Manifiesto, service worker e iconos de la PWA. |
| `pwa/README.md` | Cómo servir e instalar la PWA en el iPhone. |

## El orden recomendado

1. Lee `arquitectura.md` (10 min).
2. Sigue `guia-thinkpad.md` fases 0–2: Ollama + modelo y OpenClaw + Telegram. Eso ya te da un agente gratis que responde por Telegram.
3. Fase 4–5: Tailscale + PWA en el iPhone.
4. Fase 3 (Hermes) al día siguiente, cuando lo anterior funcione.
5. Lo avanzado (Mole → tareas por GitHub) solo cuando quieras: `como-mole-da-ordenes.md`.

## Lo más importante, en 5 líneas

- **AI World ya está identificado:** es tu propio panel `Cerebro-IA/mundo-ia.html` en estacion-ia ("AI World · Grupo Acuña"). No es un producto que instalar: es el mapa de tus agentes; los agentes se ejecutan en el ThinkPad.
- **$0 mensual es real** para el software (Ollama, OpenClaw y Hermes son open source; Telegram y la PWA son gratis). Lo que no es $0: la luz del ThinkPad encendido y tu tiempo de setup.
- **La app nativa de App Store no es gratis:** exige Apple Developer ($99/año, verificado) + Mac con Xcode. Por eso la ruta es la PWA, que se instala gratis desde Safari.
- **El modelo local no rinde como Claude.** Sirve para clasificar, resumir y redactar. Lo serio sigue necesitando criterio humano o un modelo de pago.
- **Si el ThinkPad se apaga, todo se apaga.** Telegram, cron y PWA dependen de que esté encendido y despierto.
