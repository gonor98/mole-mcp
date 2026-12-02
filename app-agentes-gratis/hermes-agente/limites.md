# Límites honestos de Hermes Agent (autónomo, gratis, en el ThinkPad)

**Fecha:** 2 dic 2026 · **Hermes Agent v0.23.5** · ThinkPad Windows, i5, 16 GB RAM

Este archivo existe para que nadie —ni Gonzalo, ni Mole, ni el coordinador— prometa algo que Hermes no puede cumplir. Todo lo que dice está verificado en la documentación oficial de Hermes o marcado como **no verificado**.

---

## 1. Si el ThinkPad se apaga, todo se apaga

- Hermes, el gateway, las rutinas y el API Server corren **en el ThinkPad**. Si se apaga, se suspende, se cierra la sesión o se va la luz, **Telegram deja de responder, los cron no corren y la PWA/API no conectan**.
- No hay "siempre prendido" gratis sin dejar la máquina encendida y con la sesión iniciada. La documentación oficial lo dice de otra forma: el gateway corre mientras la máquina está encendida; para un bot 24/7, el tutorial oficial recomienda un servidor o VPS (que no es gratis).
- Los trabajos programados que vencen mientras la máquina está apagada **no se ejecutan al encender** de forma útil: los trabajos pausados no se reanudan automáticamente, y la recuperación del programador no crea ejecuciones nuevas. Al volver, hay que revisar `hermes cron list` y disparar a mano lo que se perdió (`hermes cron run <nombre>`).
- **Consecuencia práctica:** Hermes es un agente "siempre prendido mientras el ThinkPad lo esté". Para la meta del 20 de diciembre, las rutinas son apoyo, no un sistema que trabaje mientras Gonzalo duerme con la laptop cerrada.

## 2. El modelo local no rinde como Claude

- Un modelo pequeño (7–9B) en CPU / GPU integrada sirve para clasificar, resumir, redactar y tareas cortas. Razonamiento largo, código complejo y cadenas de muchas herramientas **fallan con frecuencia**.
- En este ThinkPad (i5, 16 GB, sin GPU dedicada documentada), los modelos del catálogo probablemente salgan en **ámbar** (usan RAM del sistema, más lento), no en verde. La velocidad real no está verificada: se mide en la máquina.
- Hermes recomienda el modelo de mayor calidad que corra a **20 tokens/segundo o más**; si ninguno llega, no recomienda ninguno y Gonzalo elige a mano entre los que quepan.
- **Nunca inventar cifras de velocidad ni de calidad** del modelo local hasta medirlas.

## 3. Qué NO puede hacer Hermes solo (exige aprobación o acción de Gonzalo)

| Acción | Quién la hace | Por qué |
|---|---|---|
| Enviar un correo de ventas | Solo Gonzalo, con `/salespilot-send` tras leer el borrador | SalesPilot: aprobación obligatoria por diseño; la API de escritorio no tiene ruta de envío |
| Enviar un recordatorio de cobranza | Solo Gonzalo, aprobando el texto exacto | Cash Desk: aprobación del texto exacto + confirmación de Hermes antes de cada envío |
| Ejecutar un comando peligroso (borrar, instalar, tocar el sistema) | Nadie en automático: se niega en cron y en API; en chat interactivo pide aprobación | `approvals.mode` + `cron_mode: deny` + `unattended_mode: deny` + lista de bloqueo dura |
| Crear cuentas (Telegram, Tailscale, Google, etc.) | Solo Gonzalo, en sus dispositivos | Mole y Hermes no crean cuentas a nombre de Gonzalo |
| Pasar verificaciones de teléfono, CAPTCHA o 2FA | Solo Gonzalo | Son verificaciones humanas |
| Grabar videos, cerrar ventas por llamada | Solo Gonzalo | Trabajo humano |
| Aprobar un borrador por el agente | Nadie: el agente no puede aprobar por Gonzalo | Cash Desk: "el agente no puede aprobar un borrador por ti, aunque se lo pidas" |
| Cobrar o mover dinero | Nadie desde Hermes | Hermes no toca bancos ni pasarelas; Cash Desk solo lee CSVs y redacta |

## 4. Qué exige aprobación de Gonzalo (resumen operativo)

- **Cada correo** que sale por SalesPilot (máx. 5/día por marca).
- **Cada recordatorio de cobranza** de Cash Desk (doble: aprobar el texto exacto + confirmar el envío; si el texto cambia una palabra después de aprobar, la aprobación ya no vale).
- **Cada comando peligroso** en chat interactivo (responder `yes`/`approve` o `/approve`; sin respuesta en 300 segundos, se niega).
- **Cada cambio de modelo de un trabajo programado** (los pines de modelo son decisión del usuario; el agente no puede apuntar un trabajo a un modelo distinto).
- **Añadir a alguien a la allowlist** de Telegram o aprobar un código de emparejamiento.

## 5. Permisos de archivos y shell: qué puede tocar y cómo se limita

Hermes corre con los permisos del usuario `jdavi`: por defecto, **todo lo que Gonzalo puede hacer en su máquina, Hermes también puede intentarlo**. Los límites son capas de defensa, no una jaula:

- **Aprobación de comandos peligrosos** (`approvals.mode` en `~/.hermes/config.yaml`):
  - `smart` (por defecto): un modelo auxiliar evalúa el riesgo; lo de bajo riesgo se auto-aprueba solo para ese comando, lo genuinamente peligroso se auto-niega y lo dudoso escala a pregunta manual.
  - `manual`: siempre pregunta antes de ejecutar un comando marcado.
  - `off`: desactiva los controles (= modo YOLO). **No usar en esta máquina.**
  - `timeout: 300` segundos: sin respuesta, el comando se **niega** (falla cerrado).
  - `cron_mode: deny` (por defecto), `single_query_mode: deny`, `unattended_mode: deny`: en cron, en consultas únicas y en sesiones API/webhook, los comandos peligrosos se niegan sin preguntar.
- **Modo YOLO** (`hermes --yolo`, `/yolo`, o `HERMES_YOLO_MODE=1`): salta las preguntas de aprobación **solo en la sesión actual**. La documentación lo recomienda solo para comandos de confianza en entornos desechables. **No activarlo en el ThinkPad de Gonzalo.** Ni siquiera YOLO puede saltar la lista de bloqueo dura (borrados recursivos de raíz, fork bombs, formateo de discos, etc.): esos comandos se rechazan siempre, sin excepción.
- **Reglas de negación propias** (`approvals.deny` en `config.yaml`): lista de patrones glob que bloquean comandos incondicionalmente, incluso con YOLO. Ejemplo: `git push --force*`. Para Gonzalo se recomienda añadir, como mínimo, patrones de borrado recursivo y de envío de secretos. (La lista exacta se define en la máquina; no inventar reglas que no se han probado.)
- **Backend de terminal** (`terminal.backend`): por defecto `local` (corre en el equipo como `jdavi`). Otras opciones documentadas: `docker` (contenedor aislado), `ssh` (otro servidor), y más. En este ThinkPad, Docker no está instalado: **no prometer aislamiento por contenedor** hasta instalarlo y probarlo.
- **Escritura de archivos:** `write_file` y `patch` **no pueden tocar** rutas sensibles: `~/.ssh/`, `~/.aws/`, `~/.kube/`, `/etc/sudoers`, `~/.netrc`, almacenes de credenciales de Hermes (`auth.json`, `.env`, datos de emparejamiento) ni archivos de secretos del proyecto (`.env`, `.env.local`, `.envrc`) en ningún lugar del disco. Opcional: `HERMES_WRITE_SAFE_ROOT` confina las escrituras a un prefijo de proyecto.
- **Secretos:** `security.redact_secrets` está activado por defecto: patrones que parecen API keys, tokens o contraseñas se redactan antes de entrar en el contexto de la conversación y en los logs.
- **Gateway:** niega por defecto a quien no esté en allowlist o emparejado. **Jamás** `GATEWAY_ALLOW_ALL_USERS=true`.
- **Aislamiento entre sesiones:** una sesión no puede acceder a los datos de otra; las rutas de almacenamiento de cron están protegidas contra path traversal.
- **Escaneo de archivos de contexto:** archivos como `AGENTS.md` y `.cursorrules` se revisan antes de entrar en el prompt del sistema buscando instrucciones de inyección.

**Configuración recomendada para Gonzalo** (en `~/.hermes/config.yaml`):

```yaml
approvals:
  mode: manual        # ver cada comando marcado antes de que corra (más seguro que smart)
  timeout: 300
  cron_mode: deny
  single_query_mode: deny
  unattended_mode: deny
```

Si `manual` resulta demasiado preguntón en el uso diario, volver a `smart` (el valor por defecto) es aceptable; **nunca** poner `off`.

## 6. Cash Desk: qué hace y qué NO hace

**Sí hace:**

- Lee los CSVs que tú le das: lista genérica de facturas, exportaciones de Xero, QuickBooks Online o Stripe, y extractos bancarios de la mayoría de bancos.
- Aplica un pago **solo** cuando su referencia y su importe coinciden exactamente con una factura abierta (o varias facturas de un mismo cliente, al céntimo), en la misma moneda y de ese cliente. Todo lo demás espera en una lista de revisión donde una persona pulsa Apply o Dismiss.
- Redacta recordatorios a los **7, 14, 21 y 28 días** de vencido, en el idioma del cliente, y notas de agradecimiento por pagos recibidos.
- **Figure Lock:** rechaza cualquier cambio a importes, números de factura, fechas, IBAN o referencias, y a frases de una lista conocida (cambios de beneficiario, plazos, comisiones, amenazas). La aprobación está ligada al texto exacto: si cambia una palabra, hay que aprobar de nuevo.
- Por defecto guarda cada recordatorio aprobado como archivo **`.eml`** en `plugin-data/cash-desk/outbox/` para abrirlo y enviarlo desde tu programa de correo. Con SMTP activado, lo entrega a tu propio servidor de correo.
- Brief matutino de cobranza (plantilla en Scheduled jobs) y gestión de respuestas: una disputa pone al cliente en pausa; una promesa de pago pausa los recordatorios hasta dos días después de la fecha; un "ya pagamos" los pausa cinco días. Solo una persona puede liberar a un cliente en pausa.

**NO hace:**

- **No conecta con tu banco ni con tu contabilidad.** Solo lee los CSVs que le das. Si no importas los extractos, no sabe si te pagaron.
- **No envía nada por su cuenta.** Ni siquiera con SMTP: cada envío exige aprobación del texto exacto y una segunda confirmación de Hermes.
- **No adivina cifras.** Lo que no puede leer con certeza (fechas ambiguas, saldos o columnas de dirección ilegibles, cifras en conflicto) lo rechaza con el motivo en vez de adivinarlo. El mismo archivo nunca se importa dos veces.
- **No cobra ni mueve dinero.** No hay pagos, no hay cargos, no hay transferencias.
- **No escribe a clientes por chat.** Los recordatorios salen solo por correo (.eml o SMTP). Hermes no le da herramienta para mensajear a nadie por su cuenta.
- **Idioma — límite importante:** los recordatorios son en inglés salvo que elijas otro idioma (`default_language` o por cliente). La tabla oficial de ajustes documenta `default_language` como **`en` o `cs`** (inglés o checo). **El español no está verificado como idioma soportado.** Para clientes mexicanos, Gonzalo debe revisar el idioma de cada borrador antes de aprobarlo, o redactar la versión en español él mismo a partir del borrador. No prometer recordatorios en español automáticos.
- **Moneda:** por defecto EUR. Hay que fijar `currency: MXN` en los ajustes (ver `config-ejemplo.md` § 5). Los archivos que ya traen su propia moneda la conservan.
- Saldos abiertos por debajo de `ignore_balances_below` (por defecto 10.00) no generan recordatorio automático; se listan como retenidos para darlos de baja o perseguirlos a mano.

## 7. Dashboard Chat en Windows: qué pasa y qué alternativa usar

- El dashboard se arranca con `hermes dashboard` y abre `http://127.0.0.1:9119` en el navegador. Corre entero en tu máquina y solo escucha en localhost por defecto. Sirve para administrar configuración, claves, sesiones, cron, skills, MCP y mensajería.
- **La pestaña Chat no funciona en Windows nativo**: incrusta el TUI completo de Hermes en el navegador mediante un pseudo-terminal (PTY) por WebSocket, y eso exige un kernel POSIX (Linux, macOS o WSL). En una instalación nativa de Windows muestra un banner que apunta a WSL2. **El resto de las páginas del dashboard sí funcionan.**
- El dashboard necesita el extra `web` (FastAPI/Uvicorn) y la pestaña Chat el extra `pty` (`ptyprocess` en POSIX, `pywinpty` en Windows nativo — aunque el TUI incrustado siga exigiendo WSL).
- **Alternativa para Gonzalo (no instalar WSL2 solo por esto): Telegram.** El bot de Telegram es el chat principal con Hermes desde el iPhone: mismas capacidades de conversación, sin depender del dashboard. La terminal (`hermes` o `hermes --tui`) en el ThinkPad es la segunda vía. El dashboard queda para administración (cron, plugins, configuración), no para chatear.

## 8. Sin verificar (no prometer hasta comprobarlo en la máquina)

| Tema | Estado |
|---|---|
| `hermes gateway install` como servicio al iniciar sesión en **Windows nativo** | **No verificado en la documentación oficial** (solo Linux/systemd y macOS/launchd). Fuentes secundarias dicen que en Windows corre al iniciar sesión. Verificar en la máquina antes de prometer arranque automático. |
| Comando exacto del instalador de Windows | No se releyó la página oficial de instalación en esta pasada. Copiarlo de `hermes-agent.nousresearch.com`, no de este archivo. |
| Velocidad real del modelo local en este i5 / 16 GB | Sin cifra oficial. Se mide en la máquina con un chat de prueba. |
| Qué modelos del catálogo salen en verde/ámbar/rojo en este ThinkPad | Depende del hardware detectado. Se ve en *Settings → Providers → Local Models*. |
| Recordatorios de Cash Desk en español | `default_language` documentado: solo `en` o `cs`. Español no verificado. |
| SignalDesk | **Sin ficha en el Marketplace oficial** (búsqueda el 2 dic 2026: sin resultados). NO instalar. |
| Tailscale plan Personal gratuito | Verificación pendiente en la página oficial (fuera del alcance de este paquete Hermes; ver `arquitectura.md`). |
| Que el watcher de Mole funcione contra el API Server de Hermes | La vía HTTP está documentada; la integración con `watcher-tareas.py` no está construida ni probada. Es trabajo del coordinador, no una capacidad existente. |

## 9. Qué pasa si algo sale mal (primeros auxilios)

```powershell
hermes doctor            # diagnóstico general
hermes gateway status    # ¿está vivo el gateway? ¿el heartbeat está fresco?
hermes cron status       # ¿está vivo el programador?
hermes cron list         # trabajos, próxima ejecución, último estado
hermes gateway restart   # reiniciar tras instalar plugins o cambiar .env
```

- Si Telegram no responde: comprobar que el gateway corre, que el token es el de BotFather y que tu ID está en `TELEGRAM_ALLOWED_USERS`. `hermes pairing list` muestra emparejamientos.
- Si un trabajo de cron aparece como `blocked_config`: falta una credencial o una plataforma de entrega; el trabajo avisa una sola vez y no gasta llamadas al modelo. Corregir la configuración y reanudar.
- Si el modelo local va demasiado lento: bajar a un modelo más pequeño del catálogo (o aceptar que las rutinas tarden minutos). No subir el tamaño del modelo con 16 GB sin GPU.
- Si un envío de SalesPilot o Cash Desk falla: revisar que la contraseña de aplicación / SMTP sea correcta y que el borrador siga aprobado con el texto exacto (cualquier cambio invalida la aprobación).
