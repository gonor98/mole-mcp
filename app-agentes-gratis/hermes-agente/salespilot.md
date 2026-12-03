# SalesPilot — el escritorio de ventas dentro de Hermes

**Fecha:** 2 dic 2026 · **SalesPilot v1.1** · Requiere **Hermes Agent ≥ 0.23.0** (con v0.23.5 cumple)
**Autor del plugin:** ROCK (ranggaoscar) · Licencia MIT · No afiliado a Nous Research
**Fuente oficial:** https://hermes-agent.nousresearch.com/marketplace/hermes-salespilot

## Qué es

SalesPilot es **un escritorio de ventas con aprobación humana dentro de Hermes**: recoge empresas a partir de evidencia citada de páginas web, las califica contra tu cliente ideal (ICP), redacta el primer correo y envía **un solo correo solo después de que tú elijas "send"** en la solicitud de aprobación. Después mantiene la línea de tiempo del cliente, los prospectos calientes y las fechas de seguimiento.

La idea en una frase, de la propia ficha: *Hermes es el cerebro que hace el trabajo (buscar, investigar, escribir). SalesPilot es el espacio donde ves a tus clientes, tu progreso y las decisiones que son tuyas.*

**Todo lo que hace SalesPilot vive en local:** los datos están en `<HERMES_HOME>/plugin-data/hermes-salespilot/`. Sin telemetría.

## Instalación

```powershell
hermes plugins install <git-url> --no-enable
hermes plugins enable hermes-salespilot --no-allow-tool-override
```

Después, en Hermes Desktop → Settings → Plugins → **Rescan** (o reiniciar la app) y elegir **SalesPilot** en la barra lateral. Copiar el directorio a `~/.hermes/plugins/hermes-salespilot` y habilitarlo también funciona.

**Nota de la versión 1.1.1:** esta versión quita al modelo el acceso al transporte SMTP y a la configuración del remitente. Los ajustes de correo antiguos guardados en SQLite se conservan pero **no se usan para iniciar sesión** hasta que se revisen y confirmen de nuevo en el asistente de escritorio. Si se configura el transporte en los ajustes nativos de Hermes, esos valores siempre tienen prioridad.

## Configuración en 5 minutos (en el escritorio)

1. Instalar y habilitar el plugin (arriba) y abrir **SalesPilot** en la barra lateral de Hermes.
2. **Describir el negocio** en Settings → Brand: qué vendes y a quién se lo vendes.
   - Para Gonzalo: **ndg studio — diseño y desarrollo de sitios web para negocios en EE. UU. y México; promo vigente hasta el 15 de diciembre de 2026** (fecha fijada por Gonzalo).
3. **Definir el cliente ideal**: industrias, ubicaciones y los cargos que compran.
   - Sugerencia inicial: negocios locales en Texas (techos, dental, restaurantes, servicios) sin sitio web o con sitio viejo; dueños o gerentes que deciden.
4. **Conectar el correo** en Settings → Email sending (servidor SMTP de tu proveedor, nombre y dirección del remitente). El usuario y la contraseña del buzón van en Hermes: *Settings → Plugins → SalesPilot*. Los guarda Hermes, nunca SalesPilot. Revisar y confirmar **Save sender** antes de probar. Pulsar **Test connection**: inicia sesión una vez y no envía nada.
   - Si solo quieres mirar primero, elige el **modo solo-investigación** (research-only): nada se puede enviar.
5. **Añadir clientes**: *Import CSV* o *Find leads with Hermes*.
   - Opcional: añadir el servidor de correo entrante en **Reply tracking** para que las respuestas se emparejen automáticamente.

La tarjeta *Getting started* de la página Customers sigue estos pasos y desaparece cuando terminas.

## El tope: 5 emails al día (y qué significa en la práctica)

| Regla | Valor verificado |
|---|---|
| Máximo de emails enviados | **5 al día por marca** |
| Mismo destinatario | No se le escribe **dos veces en 7 días** |
| Envío | Solo **uno a uno**, tras aprobación; **nunca automático ni masivo** |
| "Enviado" significa | Que **tu servidor de correo lo aceptó**, no que llegó a la bandeja de entrada |

**Consecuencia para la meta de 200k:** SalesPilot NO es una herramienta de envío masivo. Con 5/día, en 18 días son 90 correos como máximo teórico. Su valor es la calidad y el seguimiento, no el volumen. El envío masivo (50/día) que Mole hace por Gmail es otro carril y no pasa por SalesPilot. *(Revisión 3-dic-2026, decide Gonzalo: un agente que envía 50 correos al día choca con la regla "los agentes nunca envían; todo queda en Aprobaciones" del `CLAUDE.md` de estacion-ia.)* No mezclarlos: un prospecto contactado por Mole no debe recibir además un correo de SalesPilot la misma semana.

## Flujo de aprobación obligatoria (cómo sale un correo)

1. Hermes investiga y califica al prospecto (solo con evidencia citada de páginas públicas) y redacta **un borrador por cliente** (idempotente: no duplica borradores).
2. El borrador espera. Nada sale.
3. Gonzalo abre el cliente en SalesPilot (escritorio) y lee el borrador, la evidencia y el historial completo.
4. Para enviar, en el chat de Hermes: `/salespilot-send <borrador>`. Hermes muestra **el correo exacto** y pregunta; Gonzalo elige **send**.
5. Sale exactamente **un** correo desde su propio buzón SMTP.

**Garantías por diseño (tabla "Safety by design" de la ficha oficial):**

| Regla | Cómo se aplica |
|---|---|
| Una persona aprueba cada correo | El correo sale solo por `/salespilot-send <borrador>` en el chat de Hermes, después de que Hermes pregunta y tú eliges *send*. Ninguna llamada de herramienta ni ningún botón puede enviar. **La API del escritorio no tiene ruta de envío.** |
| Las marcas no se mezclan | Cada marca tiene sus propios clientes, perfil y cliente ideal. Las acciones de la página se comprueban contra la marca activa. |
| "Stop" significa stop | Una respuesta pidiendo parar pone la dirección en la lista de no-contactar de la marca; los borradores y envíos a esa dirección se rechazan. |
| Sin envíos masivos | Máximo 5 emails al día por marca; misma dirección, no dos veces en 7 días. |
| Las credenciales quedan en Hermes | El login SMTP se lee a través del almacén de secretos de Hermes. Nunca se escribe en SQLite, archivos de configuración, logs ni en la página. |
| Honestidad sobre la entrega | "Enviado" = tu servidor lo aceptó, no que llegó a la bandeja. Las respuestas cuentan solo cuando responden a un correo que envió SalesPilot. |

Además: una negativa, un rebote, una petición de no-contactar o un archivado **detienen un borrador que ya estaba escrito**. Y una promesa de pago, una disputa o un "ya pagamos" cambian el estado del cliente (esto último es de Cash Desk; en SalesPilot el equivalente es el seguimiento fechado).

## Qué redacta y qué nunca envía solo

**SalesPilot sí hace:**

- Importar clientes desde CSV (con detección de duplicados; desde Excel, *Guardar como → CSV* primero).
- Buscar prospectos con Hermes (búsqueda web, solo con evidencia citada).
- Calificar contra tu cliente ideal y redactar primeros correos.
- Enviar **un** correo tras aprobación, desde tu buzón SMTP.
- Emparejar respuestas desde tu bandeja (IMAP, solo lectura), una vez configurado el seguimiento de respuestas.
- Recordatorios de seguimiento según tu ritmo. **Solo recordatorios**: los seguimientos se redactan con Hermes y se aprueban como cualquier correo.
- Varias marcas en un mismo espacio (se cambia desde el encabezado).

**SalesPilot NO hace / nunca hará:**

- Enviar nada por su cuenta. **Automático o masivo: 🚫 nunca, por diseño.**
- Excel (`.xlsx`) directamente: hay que guardar como CSV.
- Inicio de sesión con Gmail/Outlook (OAuth): **no disponible aún**. Se usa el SMTP/IMAP del proveedor con una **contraseña de aplicación**.
- Un buzón separado por marca: Hermes guarda un solo login de buzón por perfil, así que todas las marcas envían por el mismo buzón.
- Adivinar respuestas ambiguas: la comprensión de respuestas usa reglas de palabras clave en **inglés e indonesio**; una respuesta poco clara se guarda para revisión de Gonzalo en vez de adivinarla. **Consecuencia: las respuestas en español pueden quedar como "sin clasificar" y requerir revisión manual.**

## Herramientas (11 herramientas `salespilot_*`)

| Herramienta | Trabajo |
|---|---|
| `salespilot_onboard_business` | Guardar un perfil de negocio, o citarlo de una página autorizada |
| `salespilot_import_customers` | Importar un CSV autorizado con mapeo de columnas |
| `salespilot_qualify_lead` | Puntuar un prospecto con evidencia citada |
| `salespilot_research_opportunity` | Extraer citas de texto público permitido |
| `salespilot_draft_outreach` | Un borrador de correo por cliente, idempotente |
| `salespilot_plan_followups` | Siguiente paso fechado. Nunca un envío |
| `salespilot_report` | Conteos, evidencia, siguientes acciones |
| `salespilot_request_approval` | Registra una decisión de aprobación. No transmite nada |
| `salespilot_configure_mail` | Estado, comprobación de la conexión configurada por el operador, o supresión de una dirección; no puede cambiar el transporte ni el remitente |
| `salespilot_mission`, `salespilot_pipeline` | Misiones de descubrimiento y acciones de pipeline |

Skill incluido: `hermes-salespilot:salespilot`.

## Correo: qué hay que saber antes de conectar Gmail

- SalesPilot no usa OAuth de Gmail/Outlook. La vía documentada es **SMTP/IMAP del proveedor con contraseña de aplicación**.
- Las credenciales del buzón son secretos de Hermes: `SALESPILOT_SMTP_USERNAME` / `SALESPILOT_SMTP_PASSWORD`, leídas solo a través del ámbito de secretos del agente. SalesPilot nunca lee `.env`, `auth.json` ni el login de otra herramienta.
- El tráfico de correo va solo a los servidores SMTP e IMAP que configures.
- **Recomendación para Gonzalo:** conectar primero un buzón secundario o probar en modo solo-investigación; no conectar el buzón principal hasta haber enviado un correo de prueba a sí mismo y haber confirmado que llega y que el remitente se ve correcto. La contraseña de aplicación se crea en la cuenta de Google (verificación en dos pasos activada) y se guarda solo en Hermes, nunca en estos archivos.

## Cómo se usa cada día (con las rutinas)

- **Mañana:** la rutina de seguimiento (ver `rutinas.md`, Rutina 2) enumera respuestas y seguimientos vencidos. Gonzalo abre SalesPilot → **Today** (quién necesita respuesta, seguimientos debidos, borradores esperando aprobación).
- **Hot Prospects:** solo clientes que respondieron con interés, con sus propias palabras como prueba y un siguiente paso recomendado. Las respuestas automáticas, los rebotes y las respuestas neutras nunca cuentan.
- **Aprobar y enviar:** uno a uno, con `/salespilot-send <borrador>`, máximo 5 al día. Si el día ya lleva 5, el resto espera al día siguiente.
- **Si un cliente pide no ser contactado:** se marca y SalesPilot rechaza cualquier borrador o envío a esa dirección.

## Verificación pendiente en la máquina

- Que el plugin aparezca en el Marketplace de Hermes Desktop y se instale sin errores en v0.23.5.
- Que el **Test connection** SMTP funcione con la contraseña de aplicación (y que el correo de prueba llegue).
- Que `salespilot_report` devuelva datos tras importar el primer CSV de prospectos ndg.
