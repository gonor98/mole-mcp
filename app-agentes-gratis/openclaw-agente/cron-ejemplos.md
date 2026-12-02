# cron-ejemplos.md — Cron jobs y heartbeat para el agente OpenClaw de Gonzalo

> Fecha: 2 dic 2026. Zona horaria de todos los jobs: **America/Mexico_City**.
> Los cron jobs NO van en `openclaw.json`: se crean con el CLI y OpenClaw los guarda en
> `~/.openclaw/cron/jobs.json`. Cada job corre en sesión aislada (no ensucia la
> conversación principal) y entrega su resultado por Telegram.
>
> Sintaxis cron (5 campos): `minuto hora día-del-mes mes día-de-semana`
> (`0 7 * * 1-5` = 07:00 de lunes a viernes). Verificar la sintaxis con
> `openclaw cron list` después de crear cada job y probarlo con
> `openclaw cron run <nombre>`.

## Primero: el heartbeat (vigilancia continua, sin spam)

El heartbeat ya está en `openclaw.json` (`agents.defaults.heartbeat`): cada **30 min**,
de 07:00 a 22:00, el agente se pregunta si hay algo que merezca avisar, y solo escribe
si lo hay. **HEARTBEAT.md ya no existe** (retirado en OpenClaw 2026.8.1): la lista de
revisiones vive en el "monitor scratch". Para escribirla, buscar el id del job del
heartbeat y poner la lista:

```powershell
openclaw cron list --all
openclaw cron scratch <jobId> --set "- ¿Hay correos urgentes o respuestas de prospectos en Gmail? Si sí, avisa con remitente y resumen de 1 línea.
- ¿Hay una tarea en workspace/inbox sin procesar? Si sí, procésala.
- ¿Hay un vencimiento hoy o mañana (promo NDG 15 dic, pasaporte, citas)? Si sí, avisa.
- Si no hay nada urgente, no escribas nada."
```

El heartbeat cubre la vigilancia frecuente. Los cron jobs de abajo son para lo que
necesita **hora exacta** o un reporte completo.

## Los 7 cron jobs

> En cada comando, sustituye `TU_ID_NUMERICO_TELEGRAM` por tu ID numérico de Telegram.
> Los jobs que usan Gmail exigen la skill `gog` activa (OAuth hecho por Gonzalo); si
> `gog` no está, el job fallará y lo verás en `openclaw cron runs --id <jobId>`.

### 1. Resumen matutino — 07:00, lunes a viernes

```powershell
openclaw cron add --name "resumen-matutino" --cron "0 7 * * 1-5" --tz "America/Mexico_City" --session isolated --message "Arma el resumen matutino de hoy: 1) correos nuevos importantes en Gmail (ignora recibos de delivery y suscripciones salvo cobros raros), 2) respuestas de prospectos, 3) tareas vencidas o de hoy en el workspace, 4) vencimientos cercanos (promo NDG 15 dic, pasaporte). Máximo 15 líneas, en español, directo." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

### 2. Revisión de respuestas de prospectos — 13:00 y 19:00, lunes a viernes

Dos jobs (misma idea, dos horarios). Ejemplo el de las 13:00:

```powershell
openclaw cron add --name "respuestas-prospectos-13h" --cron "0 13 * * 1-5" --tz "America/Mexico_City" --session isolated --message "Revisa Gmail: ¿respondió algún prospecto de ndg studio o de Estrublock desde la última revisión? Por cada respuesta: quién, qué pide y qué sugieres contestar (borrador, no envíes nada). Si nadie respondió, no mandes mensaje." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

El de las 19:00 es idéntico con `--name "respuestas-prospectos-19h"` y `--cron "0 19 * * 1-5"`.

### 3. Vigilancia de precios de vuelos (Newark → Madrid) — 08:00, sábados

Gonzalo sigue una ruta Newark–Madrid con alertas semanales. Este job revisa si hay
cambio de precio y avisa solo si vale la pena:

```powershell
openclaw cron add --name "vuelos-ewr-mad" --cron "0 8 * * 6" --tz "America/Mexico_City" --session isolated --message "Busca el precio actual de un vuelo Newark (EWR) a Madrid (MAD), ida y vuelta, fechas flexibles en los próximos 2-3 meses. Compara con el último precio que tengas anotado en memory/ (si no hay ninguno, anota este como referencia y avísame). Avisa solo si el precio bajó de forma relevante o si hay una oferta clara; si no, no mandes mensaje." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

### 4. Recordatorio de tareas pendientes — 21:00, todos los días

```powershell
openclaw cron add --name "cierre-del-dia" --cron "0 21 * * *" --tz "America/Mexico_City" --session isolated --message "Cierre del día: lista las tareas pendientes en el workspace y en memory/ de hoy, y dime cuáles siguen abiertas y cuál es el siguiente paso de cada una. Si todo está cerrado, di 'día cerrado, nada pendiente'. Máximo 10 líneas." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

### 5. Resumen semanal de ventas y pipeline — viernes 18:00

```powershell
openclaw cron add --name "resumen-semanal" --cron "0 18 * * 5" --tz "America/Mexico_City" --session isolated --message "Resumen semanal: 1) respuestas de prospectos de la semana, 2) cotizaciones de Estrublock abiertas y su estado, 3) avance hacia la meta de 200,000 MXN antes del 20 dic (lo que sepas por memory/ y correos, sin inventar cifras), 4) lo más urgente para la próxima semana. En español, máximo 20 líneas." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

### 6. Recordatorio promo NDG (solo hasta el 15 dic) — 09:00, lunes y jueves

Job temporal: borrarlo después del 15 de diciembre de 2026.

```powershell
openclaw cron add --name "promo-ndg-15dic" --cron "0 9 * * 1,4" --tz "America/Mexico_City" --session isolated --message "Recordatorio promo NDG: la promo termina el 15 de diciembre de 2026. Revisa si hay prospectos a los que les convenga recordárselo hoy y prepárame el borrador del mensaje (no lo envíes). Si ya pasó el 15 dic, dime que este job se debe borrar." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

### 7. Revisión de bandeja de tareas de Mole — cada 2 horas, 08:00–20:00

Respaldo por si `watcher-tareas.py` no está corriendo: el agente revisa su propia
bandeja local (`workspace/inbox/`) y procesa lo que Mole le haya dejado.

```powershell
openclaw cron add --name "revisar-inbox-mole" --cron "0 8,10,12,14,16,18,20 * * *" --tz "America/Mexico_City" --session isolated --message "Revisa la carpeta workspace/inbox/: si hay archivos .md nuevos, procesa cada tarea según AGENTS.md (prepara borradores, no envíes nada sin aprobación) y mueve el archivo a procesadas/ indicando el resultado por Telegram. Si la bandeja está vacía, no mandes mensaje." --deliver --channel telegram --to TU_ID_NUMERICO_TELEGRAM
```

## Gestión de los jobs

```powershell
openclaw cron list                  # ver todos los jobs
openclaw cron show <jobId>          # detalle de uno
openclaw cron run <jobId>           # probar un job ahora mismo
openclaw cron runs --id <jobId> --limit 20   # historial de ejecuciones (para depurar)
openclaw cron pause <jobId>         # pausar sin borrar
openclaw cron resume <jobId>        # reanudar
openclaw cron remove <jobId>        # borrar (ej. promo-ndg-15dic después del 15 dic)
```

## Notas honestas

- Un job que usa Gmail sin `gog` configurado **falla en silencio** en el historial; el
  fallo no llega por Telegram. Después de crear los jobs, probar cada uno con
  `openclaw cron run` y revisar `openclaw cron runs`.
- Cada ejecución de cron es un turno completo del modelo local: en CPU tarda minutos.
  Siete jobs al día es razonable; no crear jobs cada 15 minutos, el ThinkPad se
  saturaría y los resúmenes saldrían lentos.
- Si el ThinkPad está apagado o suspendido a la hora del job, ese job **no se ejecuta
  ni se recupera**: no hay "siempre prendido" gratis sin dejar la máquina encendida.
- La sintaxis `openclaw cron add --name ... --cron ... --tz ... --session isolated
  --message ... --deliver --channel telegram --to ...` está verificada en tutoriales de
  la comunidad (dev.to, docs.claw.so); la página oficial de referencia de cron no se
  pudo leer directamente el 2 dic 2026, así que validar cada comando en la máquina
  (`openclaw cron --help`) antes de darlo por bueno.
