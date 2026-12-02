# Checklist "siempre prendido": verificación tras un reinicio

**Fecha:** 2 dic 2026. **Cuándo usarlo:** cada vez que el ThinkPad se reinicie, se
encienda tras apagarse, despierte de una suspensión o se actualice Windows. Tarda ~5
minutos y evita descubrir a mediodía que Telegram lleva horas sin responder.

## 1. Orden de arranque esperado

1. Windows inicia sesión (manual o automática).
2. Tailscale conectado.
3. Ollama arriba → puerto 11434.
4. OpenClaw arriba → puerto 18789.
5. Hermes arriba → puerto 9119.
6. Sync de tareas corriendo (cada 15 min).
7. Watchdog corriendo (cada 5 min).
8. El relevo Oracle ve al ThinkPad vivo de nuevo.

## 2. Comprobaciones (en el ThinkPad)

Marca cada casilla. Si algo falla, sigue la columna "Si falla".

| # | Comprobación | Cómo | Si falla |
|---|---|---|---|
| 1 | Tailscale conectado | Icono de Tailscale en la bandeja, o `tailscale status` en PowerShell: debe decir `logged in` y mostrar la IP 100.x | Abrir Tailscale y pulsar conectar; si pide login, iniciar sesión con la cuenta de Gonzalo |
| 2 | Ollama responde | En el navegador: `http://localhost:11434/api/tags` (debe devolver JSON), o `Test-NetConnection 127.0.0.1 -Port 11434` | Ejecutar la tarea `Agentes - Ollama` a mano (`Start-ScheduledTask`), o `ollama serve` en una terminal |
| 3 | El modelo local está descargado | `ollama list` debe mostrar `qwen2.5:7b` (o el modelo elegido) | `ollama pull qwen2.5:7b` (descarga ~4–5 GB; necesita internet) |
| 4 | OpenClaw responde | `http://localhost:18789/` en el navegador, o `Test-NetConnection 127.0.0.1 -Port 18789` | Ejecutar la tarea `Agentes - OpenClaw`; mirar su log; confirmar que Ollama ya estaba arriba antes (paso 2) |
| 5 | Hermes responde | `http://localhost:9119/` en el navegador, o `Test-NetConnection 127.0.0.1 -Port 9119` | Ejecutar la tarea `Agentes - Hermes`; mirar su log |
| 6 | Las 5 tareas programadas existen y están habilitadas | `Get-ScheduledTask -TaskName "Agentes*"` en PowerShell; todas en estado `Ready` | Recrear la que falte según `autostart.md`; revisar el Historial de la tarea que falló |
| 7 | El watchdog escribió en su log en los últimos 10 min | Abrir `<TU_RUTA>\agentes\logs\watchdog.log` y mirar la última línea (fecha/hora) | Ejecutar la tarea `Agentes - Watchdog (5 min)` a mano; revisar la ruta del log en `watchdog.ps1` |
| 8 | El sync bajó las tareas | Mirar la fecha del último `git pull` (o el log de `sync-tareas.ps1`); debe ser reciente | Ejecutar `sync-tareas.ps1` a mano y mirar el error |
| 9 | Energía: suspensión desactivada | `powercfg /query` o Configuración → Energía → Suspender: **Nunca** (con corriente) | `powercfg /change standby-timeout-ac 0` y `powercfg /change hibernate-timeout-ac 0` (como administrador) |
| 10 | Cargador conectado | Mirar el icono de batería | Conectarlo: el hub no vive de batería |

## 3. Prueba de Telegram (desde el iPhone)

1. Abre el chat del bot de OpenClaw (o de Hermes) y escribe: `hola, ¿estás despierto?`
2. **Responde en menos de 1 minuto** → todo bien. Anota la hora en la bitácora si quieres
   llevar registro.
3. **No responde en 2 minutos** → vuelve al paso 2 de esta checklist: lo más probable es
   que OpenClaw no esté arriba (paso 4) o que el ThinkPad no tenga internet/Tailscale
   (paso 1).
4. **Responde pero dice que no tiene modelo / da errores raros** → Ollama está arriba pero
   el modelo no (paso 3), o el modelo local está fallando: prueba `ollama run qwen2.5:7b
   "hola"` en el ThinkPad.

## 4. Prueba de la PWA "Mis Agentes" (desde el iPhone)

1. Abre la PWA. Debe cargar y mostrar los agentes.
2. Prueba un mensaje corto a Ollama.
3. Si no carga: probablemente Tailscale no está conectado en el iPhone o en el ThinkPad
   (paso 1), o estás fuera de casa sin Tailscale (la PWA solo llega por la tailnet fuera
   de la Wi-Fi de casa).

## 5. Prueba del relevo Oracle (una vez por semana, no cada reinicio)

1. Entra a la consola de Oracle → la instancia debe estar **Running**.
2. Billing → Cost Analysis: **$0.00**. Si hay cualquier cobro, parar y revisar.
3. El log del watcher en la VM debe tener líneas recientes (últimas horas).
4. Desde el iPhone, pide al bot de Telegram el estado: el relevo debe saber si el
   ThinkPad está vivo o caído.

## 6. Tras un corte de luz o apagado brusco

Además de todo lo anterior:

- [ ] Windows arrancó sin pedir reparación de disco (si la pide, déjala terminar).
- [ ] La hora del sistema es correcta (un reloj desfasado rompe certificados y Git).
- [ ] `git pull` en `estacion-ia` funciona (si el corte pilló un pull a medias, puede
      haber un `index.lock`: borrar `.git/index.lock` solo si ningún git está corriendo).
- [ ] Revisar el log del watchdog: debe mostrar los reinicios que hizo al volver.
- [ ] Avisar por Telegram que el hub volvió (el relevo lo hace solo si está configurado).

## 7. Registro (bitácora mínima)

Cada vez que algo falle, anota una línea (en el repo o en tus notas) con: fecha, qué
falló, qué lo causó (si se sabe) y qué se hizo. Los fallos que se repiten 2–3 veces son
los que hay que arreglar de raíz (p. ej. un retraso de arranque demasiado corto, o una
ruta que cambió tras una actualización).
