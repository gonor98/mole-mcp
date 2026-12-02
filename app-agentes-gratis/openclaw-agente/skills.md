# skills.md — Skills recomendadas para el agente OpenClaw de Gonzalo

> Fecha: 2 dic 2026. Qué es una skill: una carpeta con un archivo `SKILL.md` (nombre,
> descripción y instrucciones) que OpenClaw inyecta en el contexto del agente cuando la
> tarea lo requiere. Las skills **no** son plugins con código propio: son instrucciones.
> Por eso una skill de terceros es una decisión de seguridad: lee su `SKILL.md` antes de
> activarla.
>
> Dónde viven (en orden de prioridad, la de más arriba gana si hay dos con el mismo
> nombre): `~/.openclaw/workspace/skills/` → `<workspace>/.agents/skills/` →
> `~/.agents/skills/` → `~/.openclaw/skills/` (aquí caen las de ClawHub) → integradas.
> Ver qué está activo: `openclaw skills list --eligible`.
> Instalar de ClawHub: `openclaw skills install @owner/slug` (o `clawhub install <slug>`).
> Cada skill activa cuesta tokens en CADA llamada, así que la lista es corta a propósito:
> 6 integradas. No activar las 50+ que trae OpenClaw.

## Integradas (vienen con OpenClaw, solo se activan si su requisito se cumple)

| Skill | Para qué sirve (en el trabajo de Gonzalo) | Requisito / cómo se activa |
|---|---|---|
| **gog** | Gmail, Calendar, Drive, Contacts, Sheets y Docs desde el agente. Es la skill clave: sin ella no hay resumen matutino de Gmail ni revisión de respuestas de prospectos. | Instalar el CLI `gog` y hacer OAuth con la cuenta de Google de Gonzalo. **Solo Gonzalo** puede hacer el OAuth (es su cuenta). Sin `gog` instalado la skill no carga (gating por binario). |
| **github** | Issues, PRs, repos y revisiones en `gonor98/estacion-ia` y `mole-mcp`: leer la bitácora, revisar el pipeline, preparar commits. | CLI `gh` instalado y autenticado (`gh auth login`, lo hace Gonzalo). |
| **summarize** | Resumir textos largos, PDFs, páginas web y videos de YouTube en briefs cortos. Útil para los cron de prensa y para resumir hilos de correo. | Sin requisito externo conocido (verificar con `openclaw skills list --eligible`). |
| **himalaya** | Correo por IMAP/SMTP: listar, leer, buscar, redactar y responder. Alternativa a `gog` si el OAuth de Google da problemas. | Credenciales IMAP/SMTP de la cuenta (las pone Gonzalo; nunca en el chat ni en el repo). |
| **goplaces** | Buscar negocios en Google Places: datos, reseñas y ubicación. Sirve para prospectar negocios de EE. UU. sin sitio o con sitio viejo. | Sin requisito externo conocido (verificar). |
| **browser-automation** | Controlar páginas web con la herramienta de navegador de OpenClaw: flujos de varios pasos, login, pestañas. Para llenar formularios y convocatorias. | Requiere que la herramienta de navegador esté disponible en el gateway (verificar en la máquina). |

Estas 6 ya están en `skills.allowBundled` del `openclaw.json` de este paquete.

## Integradas que NO se activan por ahora (y por qué)

| Skill | Por qué no |
|---|---|
| `1password` | Da acceso al vault de contraseñas. No hace falta para operar; si algún día se usa, solo con aprobación explícita de Gonzalo. |
| `canvas`, `voice-call`, `camsnap`, `apple-notes`, `apple-reminders`, `slack`, `discord`, `wacli` | No corresponden al trabajo actual (o exigen macOS / cuentas que Gonzalo no usa para esto). Activarlas solo gastaría tokens. |
| `oracle` | Envía prompts a otro modelo (GPT-5.2 Pro): cuesta dinero y rompe el objetivo $0. No activar. |
| `gemini` | Igual: usa modelos de Google, no es gratis-local. No activar. |

## Comunitarias (ClawHub) — NO verificadas, NO instalar sin revisar

| Skill | Qué promete | Estado |
|---|---|---|
| `daily-digest` (Pixeyo) | Resumen matutino: calendario, tareas, correos, GitHub, clima y titulares en un mensaje. | Comunitaria, no integrada. Suena útil, pero **no verificada**: leer su `SKILL.md` y su código antes de instalar. Mientras tanto, el resumen matutino se hace con un cron job (ver `cron-ejemplos.md`), sin esta skill. |
| `self-improving-agent` | La más descargada de ClawHub (nov 2026). | Comunitaria. **No recomendada**: una skill que se reescribe a sí misma es justo el tipo de cosa que no se le da a un agente con acceso a archivos y shell sin auditarla primero. |

Regla: ninguna skill comunitaria se instala sin que Gonzalo (o Mole) haya leído su
`SKILL.md` completa. En febrero de 2026 se encontraron cientos de skills maliciosas en
ClawHub (auditoría de Koi Security, citada en guías de la comunidad); desde entonces hay
escaneo VirusTotal, pero eso no sustituye leer el archivo.

## Skills propias (a escribir cuando hagan falta)

Si una tarea se repite y no hay skill que la cubra, se escribe una propia: carpeta en
`~/.openclaw/workspace/skills/<nombre>/` con un `SKILL.md` (frontmatter con `name` y
`description` como mínimo). Candidatas futuras, **no escritas todavía**:

- `prospectos-usa`: cómo auditar un negocio sin sitio, construir el mockup y redactar el
  correo frío (el flujo que Mole ya hace con `prospector_sitios_usa`).
- `resumen-gmail`: el formato exacto del resumen matutino que Gonzalo quiere (qué
  secciones, qué se omite, cómo se reportan los cobros).

## Verificación en la máquina

```powershell
openclaw skills list              # todo lo instalado
openclaw skills list --eligible   # solo lo que realmente puede cargar (requisitos cumplidos)
openclaw skills check             # diagnostico si una skill no se usa
```
