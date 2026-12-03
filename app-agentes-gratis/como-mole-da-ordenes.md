# Cómo Mole les da órdenes a tus agentes desde el chat

**Idea:** Mole no puede tocar tu ThinkPad directamente (no hay Remote Control activado y esta VM no está en tu red). Así que las órdenes viajan como **archivos de tarea** por GitHub, y un vigilante en tu ThinkPad se las entrega a OpenClaw. Tú solo tienes que aprobar que Mole suba cada tarea.

> **Revisión 3-dic-2026 (decide Gonzalo):** en estacion-ia las órdenes entran por
> `ordenes.encolar` (MCP `grupo-ia`, herramienta `equipo_orden`), y Hermes ya tiene
> `grupo-ia` registrado en su `config.yaml`. La carpeta `Cerebro-IA/tareas/` de este
> flujo no existe en el repo: es un camino paralelo al bus de órdenes. Antes de usarlo,
> decide si OpenClaw y Hermes reciben las órdenes por `grupo-ia` en su lugar.

## El flujo completo

```
1. Tú escribes aquí (chat con Mole):
   "Pídele a OpenClaw que revise mi pipeline y me diga
    qué prospectos respondieron esta semana"

2. Mole prepara la tarea como archivo Markdown:
   estacion-ia / Cerebro-IA/tareas/tarea-2026-12-02-0930-revisar-pipeline.md
   (Mole te pide aprobación antes de subirlo a GitHub;
    cada subida a GitHub necesita tu OK)

3. Tu ThinkPad baja la tarea (cada 15 min, automático):
   sync-tareas.ps1  →  git pull de estacion-ia
                    →  copia los .md nuevos a la bandeja local
                       C:\Users\jdavi\.openclaw\workspace\inbox\

4. El vigilante se la entrega a OpenClaw (cada 60 s, automático):
   watcher-tareas.py  →  POST http://127.0.0.1:18789/hooks/agent
                        con el token secreto del hook
                      →  OpenClaw ejecuta la tarea con el modelo local
                      →  el archivo pasa a procesadas/ (o fallidas/ si falló)

5. El resultado vuelve a ti por Telegram:
   OpenClaw te escribe en el chat del bot con el resultado,
   o lo deja en un archivo de resultados que Mole revisa aquí.
   Si el resultado necesita tu aprobación (enviar un correo,
   cobrar, publicar), se queda en borrador hasta que tú digas.
```

## Formato de una tarea

Ver `tarea-ejemplo.md`. Campos:

- **Para:** openclaw (u hermes, si la tarea es para Hermes).
- **Prioridad:** baja / media / alta.
- **Tarea:** qué hay que hacer, en una frase.
- **Contexto:** datos que el agente necesita (rutas, fechas, enlaces).
- **Entrega esperada:** qué debe devolver (resumen, archivo, borrador).

El vigilante envía el contenido completo del archivo como mensaje al agente.

## Las piezas (ya construidas aquí)

| Pieza | Qué hace | Dónde va |
|---|---|---|
| `tarea-ejemplo.md` | Plantilla de tarea | Copiar a `estacion-ia/Cerebro-IA/tareas/` |
| `watcher-tareas.py` | Vigila la bandeja local e inyecta cada tarea a OpenClaw por webhook | ThinkPad, correr en segundo plano |
| `sync-tareas.ps1` | Baja las tareas nuevas de GitHub a la bandeja local | ThinkPad, tarea programada cada 15 min |

### watcher-tareas.py — cómo se usa

```powershell
# Requisitos: Python 3 instalado; OpenClaw con hooks habilitados (ver guia-thinkpad.md fase 2.4)
# El token del hook va en variable de entorno, nunca en el script:
$env:OPENCLAW_HOOK_TOKEN = "TU_HOOK_TOKEN_SECRETO"
python watcher-tareas.py --interval 60
```

Opciones: `--once` (revisa una vez y sale), `--interval SEGUNDOS` (por defecto 60), `--inbox RUTA` (por defecto `~/.openclaw/workspace/inbox`). Escribe `watcher.log` junto al script. No necesita librerías externas (solo Python estándar).

### sync-tareas.ps1 — cómo se usa

```powershell
# Rutas por defecto: C:\Users\jdavi\Documents\Estacion-IA-Nat y la bandeja de OpenClaw.
# Si las tuyas son otras: .\sync-tareas.ps1 -RepoPath <clon> -InboxPath <bandeja>
.\sync-tareas.ps1
```

Para que corra solo cada 15 min, créalo como Tarea Programada en Windows (Programador de tareas → Crear tarea básica → cada 15 minutos → `powershell.exe -File C:\ruta\sync-tareas.ps1`).

## Otras vías (sin código, funcionan hoy)

- **Telegram manual:** copias el texto que Mole te preparó aquí y se lo pegas al bot. Cero instalación, pero lo haces tú a mano.
- **n8n (ya instalado en el ThinkPad):** un nodo HTTP Request a `http://127.0.0.1:18789/hooks/agent` con el token del hook hace lo mismo que el watcher, con interfaz visual. Es la vía que la propia documentación de OpenClaw sugiere para n8n/Make/Zapier.
- **Claude Code Remote Control (cuando lo actives):** te da a TI el control de tus sesiones locales desde el teléfono. No le da acceso a Mole; es para que tú dirijas.

## Límites honestos de este flujo

- **Cada tarea que Mole sube a GitHub necesita tu aprobación** en el chat (las escrituras en GitHub piden permiso). No es un tubo automático sin ti: tú eres el filtro.
- **El resultado tarda:** git pull cada 15 min + watcher cada 60 s + modelo local lento en CPU. Una tarea puede tardar de minutos a media hora en volver. No es un chat en vivo; para eso está Telegram directo.
- **El ThinkPad debe estar encendido.** Si está apagado o suspendido, las tareas se acumulan en GitHub y se procesan al despertar.
- **Mole no puede auto-aprobar envíos.** Si la tarea termina en "enviar correo" o "cobrar", el agente lo deja en borrador y espera tu sí en Telegram o en su panel.
- **Hermes no tiene webhook `/hooks/agent`.** Este flujo es para OpenClaw. Para Hermes, la vía equivalente es su API Server HTTP (`POST /v1/chat/completions`) o su gateway WebSocket; el watcher actual no lo cubre y habría que adaptarlo.
- **Si el token del hook se filtra, quien lo tenga puede inyectar tareas.** Guárdalo solo en tu máquina, en variable de entorno, nunca en el repo ni en el chat.
