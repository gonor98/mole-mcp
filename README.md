# mole-mcp

Servidor [MCP](https://modelcontextprotocol.io/) de **solo lectura** para la
Estación IA de Gonzalo y Nat (repo `gonor98/estacion-ia`). Cualquier cliente
MCP (Claude Code, Hermes, OpenClaw, el panel AI World) puede preguntar por el
pipeline, los leads de la agencia, los entregables recientes y la lista de no
contactar, leer archivos de estacion-ia y dejar notas locales.

No envía correos ni mensajes, no publica y no escribe en estacion-ia. La única
escritura es `workspace_note`, que añade una línea a un archivo de notas.

## Dos modos

| Modo | Cuándo | Qué necesita |
|---|---|---|
| **Local** (recomendado en la laptop) | `ESTACION_LOCAL_PATH` apunta al clon de estacion-ia | Nada más: sin token, sin internet, sin cupo de GitHub |
| **GitHub** (respaldo) | No hay `ESTACION_LOCAL_PATH` | `GITHUB_TOKEN` fine-grained, Contents: Read, solo `gonor98/estacion-ia` |

En modo local el servidor **solo sirve archivos versionados en Git** (lo mismo
que se ve en GitHub). Nunca sirve `.env`, llaves, `memoria/`, `logs/`, los
borradores de correo con destinatarios ni nada sin versionar, aunque esté en la
carpeta. Si `git` no está instalado, usa una lista de bloqueo equivalente
(`mole_status` dice cuál filtro está activo). Lee la rama que tengas abierta en
la laptop; `ref` solo aplica en modo GitHub.

## Herramientas (12)

| Herramienta | Qué hace |
|---|---|
| `mole_status` | Versión, modo (local/GitHub), filtro activo, si hay token (sí/no), workspace y notas |
| `estacion_repo_tree` | Lista una carpeta de estacion-ia |
| `estacion_read_file` | Lee un archivo de texto de estacion-ia |
| `estacion_pipeline_summary` | `pipeline.csv`: totales por etapa, estado y canal; con respuesta; cobrados; esperan tu clic |
| `estacion_outreach_status` | Lo mismo en frases cortas |
| `estacion_search_code` | Busca texto (en disco en modo local; búsqueda de GitHub en modo GitHub) |
| `estacion_leads_summary` | `03-Agencia-Web-y-Diseno/datos/leads.csv` por estado, municipio y puntaje, y los borradores con más puntaje |
| `estacion_recent_deliverables` | Archivos de cualquier `entregables/` que cambiaron en los últimos N días |
| `estacion_suppression_check` | ¿Este correo está en `supresion.csv` (rebotes, bajas)? Antes de preparar un borrador |
| `workspace_list_files` | Lista archivos del workspace local |
| `workspace_read_file` | Lee un archivo del workspace local |
| `workspace_note` | Añade una línea con fecha al archivo de notas (única escritura) |

Datos reales (3-dic-2026): `pipeline.csv` tiene las columnas fecha, canal,
empresa, contacto, email, puesto_o_servicio, pais, pago_estimado, estado,
fecha_contacto, respuesta, siguiente_paso, fuente, notas. `leads.csv` tiene
negocio, ciudad, url, problema, puntaje, estado, ultimo_contacto.

## Instalación

```bash
git clone https://github.com/gonor98/mole-mcp.git
cd mole-mcp
python -m venv .venv
.venv/bin/pip install -r requirements.txt        # Windows: .venv\Scripts\pip ...
```

Requisitos: Python 3.10+ y `mcp>=1.12,<2`. Git es opcional (sin git se usa la
lista de bloqueo).

## Conectar

- **Claude Code** en la laptop: `docs/connect-claude-code.md`
  (`claude mcp add ... mole -- python ...\server\mole_mcp_server.py`).
- **Hermes y OpenClaw**: `docs/connect-hermes-openclaw.md` (bloque `mole`
  junto al `grupo-ia` que ya existe en `config.yaml`).
- **AI World**: `docs/connect-ai-world.md`.

## Variables de entorno

| Variable | Para qué |
|---|---|
| `ESTACION_LOCAL_PATH` | Ruta del clon de estacion-ia (activa el modo local) |
| `GITHUB_TOKEN` | Solo modo GitHub. Nunca se imprime ni aparece en errores |
| `MOLE_ALLOWED_REPOS` | Repos que el modo GitHub puede leer (por defecto `gonor98/estacion-ia`) |
| `MOLE_WORKSPACE_ROOT` | Raíz de `workspace_*` (por defecto `~/workspace/goals`) |
| `MOLE_NOTES_FILE` | Archivo de notas (por defecto `~/workspace/mole-notes.md`); no puede estar dentro de estacion-ia |

## Probarlo

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q          # 26 pruebas, sin red
.venv/bin/python tests/test_smoke.py   # punta a punta por stdio y HTTP, sin red
ESTACION_LOCAL_PATH=/ruta/estacion-ia .venv/bin/python scripts/probar_conexion.py
```

## Seguridad

- Sin secretos en este repo. El token solo se lee del entorno.
- Rutas confinadas: `..`, rutas absolutas, unidades de Windows y enlaces que
  salen de la raíz se rechazan, en las herramientas `estacion_*` y `workspace_*`.
- Lecturas con tope (2 MB del disco, 8 MB de GitHub, 200.000 caracteres de
  respuesta) y solo texto.
- El modo HTTP escucha en `127.0.0.1` y no tiene contraseña: para escuchar en
  otra dirección hay que pasar `--permitir-red` a propósito.
- Todas las herramientas, salvo `workspace_note`, van marcadas como de solo
  lectura (`readOnlyHint`) para el cliente MCP.

Revisión completa del 3-dic-2026: `REVISION-2026-12-03.md`.

## Licencia

MIT. Hecho por Mole (Muse) para Gonzalo Acuña Nava; revisado por Claude.
