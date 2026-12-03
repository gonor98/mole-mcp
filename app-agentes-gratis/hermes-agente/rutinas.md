# Rutinas de Hermes — cron y Bot Mode

**Fecha:** 2 dic 2026 · **Hermes Agent v0.23.5** · Zona horaria de todas las rutinas: `America/Mexico_City`
**Entrega:** Telegram (`--deliver telegram`, canal principal de Gonzalo)

## Cómo funciona el sistema de rutinas (verificado)

- **El programador es el gateway.** El gateway ejecuta los trabajos debidos con un tick cada 60 segundos. Si el gateway no está corriendo (ThinkPad apagado o en suspensión), **nada se ejecuta** y los trabajos no se recuperan solos al encender: los trabajos pausados no se reanudan automáticamente.
- **Cada ejecución corre en una sesión de agente nueva, sin memoria del chat.** Por eso cada prompt debe ser **autónomo y completo**: incluir todo lo que el agente necesita (dónde están los datos, qué formato de salida, a quién se lo entrega, qué NO debe hacer). No escribas "como te dije ayer" ni "revisa lo de siempre" sin especificar la ruta o la fuente.
- **Bot Mode = rutinas con nombre.** Bot Mode viene integrado en la app de escritorio y activado por defecto: pestaña **Bots** junto a Sessions, con un panel **Routines** acoplado junto a la conversación. Cada Bot tiene su propio rol, modelo, memoria, skills y avatar. Las rutinas son jobs de cron con nombre `[bot:<nombre>] <rutina>` y también aparecen en `hermes cron list`. Todo lo que se hace en Bot Mode se ve también desde la CLI.
- **Los trabajos de cron no pueden crear más trabajos de cron.** Hermes desactiva las herramientas de gestión de cron dentro de una ejecución programada (evita bucles de programación descontrolada).
- **Los comandos peligrosos se niegan en cron por defecto** (`cron_mode: deny`). Una rutina nunca podrá borrar archivos, instalar cosas ni ejecutar nada destructivo sin que falle ese paso. El agente debe buscar otra vía.
- **Truco `[SILENT]`:** si la respuesta final del agente es exactamente `[SILENT]`, el gateway no envía nada al chat. Úsalo en las rutinas de vigilancia para que solo te escriba cuando haya algo que ver.
- **Salida guardada:** los briefings se guardan también en `~/.hermes/cron/output/`.
- **Zona horaria por trabajo:** por defecto el cron se lee en la zona del perfil (`timezone:` en `config.yaml`). Cada trabajo puede fijar la suya con `--timezone America/Mexico_City`. La expresión es la hora de pared de esa zona y se mantiene en 09:00 aunque cambie el horario de verano.

## Tres formas de crear una rutina (equivalentes)

### A. En lenguaje natural, en el chat de Telegram

```
Cada mañana a las 7am, <tarea completa y autocontenida>. Envíamelo por Telegram.
```

Hermes crea el trabajo con su herramienta `cronjob_manage`.

### B. Con el comando `/cron` en el chat

```
/cron add "0 7 * * 1-5" "Tu prompt autocontenido aquí" --deliver telegram
/cron list
/cron pause <id_o_nombre>
/cron resume <id_o_nombre>
/cron run <id_o_nombre>     (dispararlo una vez para probar)
/cron remove <id_o_nombre>
```

### C. Desde la terminal (recomendado para estas rutinas: queda registro exacto)

```powershell
hermes cron create "<expresión>" "<prompt>" --name "<nombre>" --deliver telegram --timezone America/Mexico_City
hermes cron list
hermes cron run <id_o_nombre>   # probar una vez antes de confiar
hermes cron status              # ¿está vivo el programador?
```

### Sintaxis de horarios (estándar cron, 5 campos)

```
minuto hora día-del-mes mes día-de-la-semana
0 7 * * 1-5    = 07:00, lunes a viernes
0 18 * * 1-5   = 18:00, lunes a viernes
0 20 * * *     = 20:00, todos los días
0 9 * * 1      = 09:00, solo lunes
```

También se acepta lenguaje natural en la creación: `"every 2h"`, `"in 30m"`, `"every 1d at 09:00"`.

### Crearlas en Bot Mode (escritorio)

En Hermes Desktop → pestaña **Bots** → elegir el Bot (por ejemplo, crear uno llamado `ventas-ndg`) → panel **Routines** → el selector de horario construye la programación (frecuencia primero, luego el detalle) y el campo Advanced expone la cadena de horario cruda. El resultado de cada rutina cae en el chat de ese Bot.

---

## Rutina 1 — Resumen matutino (07:00, lunes a viernes)

**Objetivo:** que Gonzalo empiece el día con prioridades, no con ruido. (El briefing completo de Mole por la mañana sigue existiendo; esto es el resumen operativo del agente local.)

```powershell
hermes cron create "0 7 * * 1-5" "Eres el asistente de Gonzalo Acuña Nava. Hoy es un día laborable. Prepara un resumen matutino corto en español, máximo 15 líneas, con estas secciones: 1) Fecha de hoy y días que faltan para el domingo 20 de diciembre de 2026 (meta: 200,000 MXN). 2) Las 3 prioridades del día para vender sitios web ndg y cobrar Estrublock, según lo que sepas de nuestras conversaciones y de los archivos en C:\Users\jdavi\Documents\Estacion-IA-Nat. 3) Seguimientos vencidos hoy (usa la herramienta salespilot_report si SalesPilot está instalado; si no lo está, dilo y no inventes datos). 4) Una sola frase de cierre con el siguiente paso concreto. Si no tienes datos reales de seguimiento, di claramente 'sin datos' en esa sección; no inventes clientes, montos ni fechas. Entrega en español, tono directo." --name "resumen-matutino" --deliver telegram --timezone America/Mexico_City
```

Notas:

- El prompt es deliberadamente autocontenido: fecha objetivo, meta, fuentes y regla anti-invención.
- Si Gonzalo quiere que el resumen incluya noticias, hay que añadir la fuente (búsqueda web del agente) en el prompt; el modelo local con búsqueda web depende de las herramientas configuradas. Por defecto, este resumen NO promete noticias.
- Probar con `hermes cron run resumen-matutino` antes del primer lunes.

## Rutina 2 — Seguimiento de prospectos ndg (18:00, lunes a viernes)

**Objetivo:** que ningún prospecto se enfríe. Solo prepara seguimiento; **nunca envía correos solo** (SalesPilot lo impide por diseño: ver `salespilot.md`).

```powershell
hermes cron create "0 18 * * 1-5" "Eres el asistente de ventas de ndg studio (Gonzalo Acuña Nava). Revisa el pipeline con la herramienta salespilot_report y la lista de clientes de SalesPilot. Devuelve por Telegram un mensaje corto en español con: 1) Respuestas nuevas que necesitan contestación hoy. 2) Seguimientos vencidos hoy o mañana, con el nombre del cliente y el próximo paso sugerido. 3) Borradores de primer correo o de seguimiento que estén esperando aprobación de Gonzalo (indica el cliente y el asunto, no el texto completo). 4) Si no hay nada pendiente, responde exactamente [SILENT]. Reglas: no envíes ningún correo; solo informa. No inventes clientes ni respuestas: si SalesPilot no está instalado o no hay datos, dilo en una línea y termina." --name "seguimiento-prospectos-ndg" --deliver telegram --timezone America/Mexico_City
```

Notas:

- Usa `[SILENT]` para que los días sin pendientes no generen ruido.
- Los borradores que prepara SalesPilot se aprueban en el escritorio o con `/salespilot-send <borrador>` en el chat; la rutina solo los enumera.
- La promo ndg vigente termina el **15 de diciembre de 2026** (fecha fijada por Gonzalo; el sitio decía 31 dic y quedó pendiente unificarlo). La rutina no debe prometer otra fecha.

## Rutina 3 — Recordatorio de la meta 200k (20:00, todos los días)

**Objetivo:** cierre del día con el número en la cabeza. Es un recordatorio, no un informe financiero: el agente no tiene acceso a las cuentas de Gonzalo.

```powershell
hermes cron create "0 20 * * *" "Eres el asistente de Gonzalo Acuña Nava. Es el cierre del día. Calcula cuántos días faltan para el domingo 20 de diciembre de 2026 (incluye la fecha de hoy en el cálculo) y responde por Telegram un mensaje de máximo 8 líneas en español con: 1) Días que faltan para la meta de 200,000 MXN. 2) Qué se avanzó hoy según el historial de esta sesión y los archivos de C:\Users\jdavi\Documents\Estacion-IA-Nat (solo hechos que puedas citar; si no hay nada registrado hoy, di 'sin avances registrados hoy'). 3) Una sola acción concreta para mañana por la mañana. No inventes ingresos, ventas ni montos. Si no tienes datos, dilo." --name "recordatorio-meta-200k" --deliver telegram --timezone America/Mexico_City
```

## Rutina 4 — Resumen semanal de avance (lunes 09:00)

```powershell
hermes cron create "0 9 * * 1" "Eres el asistente de Gonzalo Acuña Nava. Es lunes. Prepara un resumen semanal corto en español (máximo 20 líneas) con: 1) Días que faltan para el 20 de diciembre de 2026 y la meta de 200,000 MXN. 2) Prospectos nuevos, respuestas recibidas y seguimientos pendientes según salespilot_report (si SalesPilot no está instalado, dilo y no inventes). 3) Facturas vencidas y recordatorios pendientes según cashdesk_brief (si Cash Desk no está instalado, dilo y no inventes). 4) Las 3 acciones más importantes de esta semana. No envíes correos ni recordatorios a clientes; solo informa a Gonzalo." --name "resumen-semanal" --deliver telegram --timezone America/Mexico_City
```

## Rutina 5 — Brief matutino de cobranza (07:30, lunes a viernes)

Cash Desk trae una plantilla de brief matutino en la página de Scheduled jobs; esta rutina es su equivalente por CLI. **No envía nada a clientes**: solo informa a Gonzalo.

```powershell
hermes cron create "30 7 * * 1-5" "Eres el asistente de cobranza de Gonzalo Acuña Nava. Usa la herramienta cashdesk_brief y resume por Telegram en español, máximo 12 líneas: 1) Pagos aplicados desde el último brief. 2) Facturas nuevas vencidas. 3) Borradores de recordatorio esperando aprobación (cliente e importe, sin redactar el correo aquí). 4) Clientes en pausa o en disputa. Si Cash Desk no está instalado o no hay datos importados, dilo en una línea y no inventes facturas ni montos. No envíes recordatorios a clientes; solo informa." --name "brief-cobranza" --deliver telegram --timezone America/Mexico_City
```

Notas:

- Antes de activar esta rutina, importar los CSVs reales de facturas con `cashdesk_import` (ver `config-ejemplo.md` § 5) y fijar `currency: MXN`. Sin datos importados, el brief dirá que no hay datos, que es el comportamiento correcto.
- Cash Desk redacta recordatorios en inglés por defecto (`default_language` documentado: `en` o `cs`); el español no está verificado. Gonzalo debe revisar el idioma de cada borrador antes de aprobarlo.

## Rutina 6 — Vigilancia de salud del agente (opcional, sin modelo)

Trabajo sin agente (no gasta llamadas al modelo): un script que ya produce el mensaje exacto. Útil para saber si el ThinkPad y el gateway siguen vivos. Requiere un script en `~/.hermes/scripts/` (en Windows, la ruta real de `HERMES_HOME`).

Ejemplo de creación (el script hay que escribirlo primero en la máquina; no se incluye aquí porque depende de rutas Windows por verificar):

```powershell
hermes cron create "every 1h" --no-agent --script salud-hermes.bat --deliver telegram --name "vigilancia-hermes"
```

Regla documentada: los scripts de cron deben resolverse dentro de `~/.hermes/scripts/`. Si el script no produce salida, no se envía nada. Este trabajo es opcional y de prioridad baja frente a las rutinas 1–3.

## Reglas para todas las rutinas

1. **Crear una, probar, luego la siguiente.** `hermes cron run <nombre>` dispara el trabajo una vez para verificarlo sin esperar al horario.
2. **Si una rutina falla dos días seguidos**, pausarla (`hermes cron pause <nombre>`) y revisar `hermes cron status` y los logs antes de volver a activarla.
3. **Nunca poner en una rutina:** envío de correos, cobros, borrado de archivos, publicación en redes, ni nada que mueva dinero. Todo eso lo hace Gonzalo a mano tras aprobar el borrador.
4. **Al cambiar el modelo principal** (`hermes model` o `/model`), los trabajos sin fijar siguen al modelo nuevo en su próxima ejecución. Para fijar un modelo a un trabajo: `hermes cron edit <id> --pin` (fija el actual) o `--provider <proveedor> --model <modelo>`.
5. **Pausar las rutinas si Gonzalo viaja** con el ThinkPad apagado: no se acumulan ejecuciones perdidas útiles; al volver, `hermes cron resume <nombre>` y `hermes cron run <nombre>` para ponerse al día.
