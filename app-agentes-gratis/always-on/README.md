# Always-on: diseño completo (ThinkPad + relevo Oracle)

**Fecha:** 2 dic 2026. **Idea en una frase:** el "siempre prendido" gratis no es una nube
mágica: son **tres capas** que se cubren entre sí. El ThinkPad encendido hace el trabajo
pesado, el Task Scheduler + watchdog lo levantan solo tras cada reinicio, y el relevo
Oracle (ver `../gpu-gratis/relevo-oracle.md`) guarda la cola y avisa cuando el ThinkPad
se cae. Si las tres capas fallan a la vez, todo lo importante sigue guardado en GitHub.

## Las tres capas

```
CAPA 1 — THINKPAD ENCENDIDO (el hub: Ollama + OpenClaw + Hermes)
   │  Debe estar encendido y despierto. Si se apaga, se apaga todo lo demás.
   │  Se protege con: energía siempre conectada, sin suspensión, inicio automático.
   ▼
CAPA 2 — TASK SCHEDULER + WATCHDOG (levantarlo solo)
   │  Tareas programadas que arrancan los servicios al iniciar sesión / al arrancar,
   │  con reintentos. Un watchdog en PowerShell vigila los puertos cada 5 min y
   │  reinicia lo que esté caído. Archivos: autostart.md, watchdog.ps1.
   ▼
CAPA 3 — RELEVO ORACLE (el que nunca duerme)
   │  VM Always Free (2 OCPU / 12 GB) que guarda la cola de tareas y avisa por
   │  Telegram cuando el ThinkPad no responde. No ejecuta agentes ni modelos.
   │  Detalle en ../gpu-gratis/relevo-oracle.md.
   ▼
RED — TAILSCALE (une las tres capas)
   iPhone, ThinkPad y relevo en la misma tailnet (plan Personal, $0).
   Sin Tailscale, el iPhone solo llega al ThinkPad en la misma Wi-Fi.
```

## Componentes y puertos (confirmar en la máquina)

| Servicio | Puerto | Qué hace | Quién lo levanta |
|---|---|---|---|
| Ollama | **11434** | Modelos locales (qwen2.5:7b) | Task Scheduler al iniciar sesión + watchdog |
| OpenClaw gateway | **18789** | Telegram, cron, hooks | Task Scheduler al iniciar sesión + watchdog |
| Hermes gateway/dashboard | **9119** | Local Models, SalesPilot | Task Scheduler al iniciar sesión + watchdog |
| watcher-tareas.py | (sin puerto; lee `Cerebro-IA/tareas/`) | Inyecta tareas de Mole a OpenClaw | Task Scheduler + `sync-tareas.ps1` cada 15 min |
| Tailscale | (servicio del sistema) | Red privada | Se inicia solo con Windows (servicio) |
| Relevo Oracle (watcher + health checker) | 22 (SSH), gateway según se defina | Cola + avisos por Telegram | systemd en la VM (siempre encendido) |

> **Los puertos 18789 y 9119 son los de la arquitectura base (`arquitectura.md`).**
> Antes de confiar en el watchdog, confirma en el ThinkPad que OpenClaw escucha
> realmente en 18789 y Hermes en 9119 (`netstat -ano | findstr 18789`).
> Si cambian, actualiza las variables del script.

## Orden de arranque (tras encender o reiniciar)

1. Windows inicia sesión (o arranca sin sesión, según la tarea; ver `autostart.md`).
2. Tailscale se conecta (servicio automático).
3. Ollama arranca (Task Scheduler, al iniciar sesión).
4. OpenClaw arranca (después de Ollama; depende de él para el modelo local).
5. Hermes arranca.
6. `sync-tareas.ps1` hace el primer `git pull` y `watcher-tareas.py` empieza a vigilar.
7. El watchdog empieza su ronda cada 5 min.
8. El relevo Oracle detecta que el ThinkPad volvió y suelta la cola pendiente.

## Qué pasa si se apaga (tabla de fallos)

| Fallo | Qué se pierde | Qué se recupera solo al encender |
|---|---|---|
| Suspensión / hibernación del ThinkPad | Todo deja de responder (Telegram, PWA, cron). Las tareas que lleguen en ese rato quedan en GitHub o en la cola del relevo | Al despertar, Task Scheduler **no** re-ejecuta lo que se perdió; el watchdog (si sigue corriendo) reinicia los servicios caídos. Las tareas en cola se procesan al volver |
| Apagado / corte de luz del ThinkPad | Igual que arriba, más el tiempo de arranque de Windows | Al encender e iniciar sesión, las tareas programadas arrancan los servicios. El watchdog cubre los que fallen. El relevo Oracle avisa de la caída y guarda la cola |
| Cierre accidental de una ventana (Ollama, OpenClaw, Hermes) | Solo ese servicio | El watchdog lo detecta en ≤5 min por su puerto y lo reinicia (ver `watchdog.ps1`) |
| Reinicio de Windows Update | Todo, durante el reinicio | Igual que un apagado, siempre que el inicio de sesión sea automático o alguien inicie sesión. **Ojo:** tras una actualización, Windows puede pedir iniciar sesión: sin sesión, las tareas "al iniciar sesión" no corren (ver `autostart.md`) |
| Caída del relevo Oracle | La cola y los avisos; el ThinkPad sigue trabajando | systemd lo rearranca; si Oracle lo reclamó por inactividad, hay que recrearlo (scripts en GitHub) |
| Caída de internet en casa | El ThinkPad trabaja en local, pero Telegram, Tailscale y GitHub no llegan | Al volver internet, Tailscale reconecta y el `git pull` se pone al día |
| Caída de Tailscale | El iPhone no llega al ThinkPad fuera de casa; en la misma Wi-Fi la PWA puede seguir funcionando por IP local | Tailscale reconecta solo al volver el servicio |

**Lo que nunca se pierde:** todo lo que está en GitHub (`estacion-ia`, `mole-mcp`) y en
Google Drive. **Lo que sí se pierde:** lo que solo estaba en memoria (una conversación
sin guardar, un trabajo a medias sin checkpoint, una sesión de Kaggle/Colab sin guardar
en `/kaggle/working/` o Drive).

## Energía y suspensión (lo que hay que cambiar en el ThinkPad)

- **Conectar siempre el cargador.** Un portátil con batería no es un servidor: si se va la
  luz, la batería da minutos, no horas.
- **Desactivar la suspensión:** Configuración → Sistema → Energía → "Suspender" en
  **Nunca** (con corriente). O por línea de comandos (como administrador):
  `powercfg /change standby-timeout-ac 0` y `powercfg /change hibernate-timeout-ac 0`.
- **Desactivar la hibernación** si molesta al arrancar servicios:
  `powercfg /hibernate off` (como administrador). Ojo: esto también quita el "inicio
  rápido"; es preferible para un hub que debe arrancar limpio.
- **La pantalla sí puede apagarse** (no afecta a los servicios): `powercfg /change
  monitor-timeout-ac 10`.
- **"Inicio rápido" de Windows:** con inicio rápido, un "apagado" no es un arranque limpio
  y algunas tareas "al arrancar el sistema" no se disparan. Para un hub, desactívalo
  (Panel de control → Opciones de energía → "Elegir el comportamiento de los botones
  de inicio/apagado") o usa **Reiniciar** en lugar de Apagar.
- **Windows Update:** pon las horas activas para que no reinicie en horario de trabajo, y
  revisa tras cada actualización que los servicios volvieron (ver checklist).

## El watchdog (resumen)

`watchdog.ps1` comprueba cada 5 min (por Task Scheduler) si los puertos 11434, 18789 y
9119 responden. Si uno no responde, intenta reiniciar ese servicio y lo escribe en un
log. No inventa rutas: las rutas de arranque se configuran en variables al inicio del
script (ver el archivo). Si una ruta no está configurada, el watchdog **avisa en el log y
no hace nada** con ese servicio: mejor no reiniciar a ciegas que romper algo.

## Costo real del always-on

- **$0/mes** en software (Task Scheduler y PowerShell vienen con Windows; Tailscale
  Personal $0; Oracle Always Free $0).
- Costos que no son $0: la electricidad del ThinkPad encendido 24/7, y el desgaste de
  tener un portátil siempre encendido. Si el objetivo es vender antes del 20 dic, el
  always-on compite con el tiempo de vender: primero que Telegram responda cuando el
  ThinkPad está despierto; el relevo Oracle, después.

## Archivos de esta carpeta

- `README.md` — este diseño.
- `watchdog.ps1` — script de vigilancia y reinicio.
- `autostart.md` — cómo crear las tareas en Task Scheduler.
- `checklist-siempre-prendido.md` — verificación tras cada reinicio.
