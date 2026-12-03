# Reporte de pruebas — mole-mcp

## 2026-12-03 — mole-mcp 0.2.0 (revisión de Claude)

Entorno: Linux, Python 3.13.18, paquete `mcp` 1.30.0. Copia de solo lectura de
estacion-ia en `/home/user/estacion-ia` (rama `claude/quirky-euler-g53ble`,
commit 38dfd3a del 3-dic, 12.339 archivos versionados). Todo se corrió sin
tocar estacion-ia.

### 1. Las pruebas de 0.1.0, antes de cambiar nada

`python tests/test_smoke.py` (el original): `initialize`, `list_tools` (9
herramientas) y `mole_status` pasaron; después se cayó en
`workspace_list_files` con `JSONDecodeError`, porque esperaba
`~/workspace/goals` de la VM de Muse. La última comprobación además necesitaba
internet. Resultado: 3 comprobaciones bien y luego error; la prueba no era
reproducible fuera de esa VM.

### 2. Pruebas nuevas (sin red)

- `python -m pytest -q` → **26 passed** (25 unitarias + el smoke de punta a
  punta). Cubren modo local con y sin git, confinamiento de rutas (`..`,
  rutas absolutas, enlaces que salen de la raíz, patrón `../*`), secretos
  bloqueados aunque estén en la carpeta o versionados por error, binarios,
  topes de tamaño, modo GitHub con respuestas simuladas (repo no permitido,
  `..` en la ruta, token borrado de los errores), notas de una sola línea y
  fuera de estacion-ia, y las tres herramientas nuevas.
- `python tests/test_smoke.py` → `SMOKE TEST OK: stdio y streamable-http, 12
  herramientas, sin red` (contra un estacion-ia falso con trampas).

### 3. Conexión real con un cliente MCP (`scripts/probar_conexion.py`)

`ESTACION_LOCAL_PATH=/home/user/estacion-ia`, cliente = paquete `mcp`
(`ClientSession`). Por **stdio** y por **streamable-http** en
`http://127.0.0.1:<puerto>/mcp`, mismo resultado en los dos:

```
initialize -> mole-mcp 0.2.0, protocolo 2025-11-25
list_tools -> 12 herramientas
[OK] mole_status                  modo=local, filtro=git: solo archivos versionados, 12339 visibles
[OK] estacion_repo_tree           24 entradas en /
[OK] estacion_read_file           CLAUDE.md, 3,594 caracteres
[OK] estacion_pipeline_summary    204 filas; contactado 100, por_contactar 43, perdido_o_frio 26,
                                  espera_tu_clic 19, respondio 9, cotizado 5, cobrado 2; con_respuesta 34
[OK] estacion_outreach_status     712 caracteres de resumen
[OK] estacion_search_code         "Estrublock": 5 coincidencias (tope pedido)
[OK] estacion_leads_summary       50 leads; borrador 37, cerrado-sin-respuesta 6, descartado 4,
                                  correo-rebotado 2, pausado 1
[OK] estacion_recent_deliverables 8 entregables en 7 días (historial de git)
[OK] estacion_suppression_check   1 consultado, 0 suprimidos
[OK] workspace_list_files         3 archivos (MOLE_WORKSPACE_ROOT=docs/ de este repo)
[OK] workspace_read_file          connect-ai-world.md
[OK] estacion_read_file Cerebro-IA/.env     -> negado (bloqueado por seguridad)
[OK] estacion_read_file ../fuera-del-repo   -> negado (fuera de la raíz)
TODO OK
```

Tiempos: 3 a 25 ms por llamada; la búsqueda en disco, 0.3 a 0.5 s.

### 4. Modo GitHub (respaldo), en vivo

Sin `ESTACION_LOCAL_PATH` y con un token de la sesión: `estacion_pipeline_summary`
leyó `gonor98/estacion-ia@main` → **128 filas**, y `estacion_repo_tree` respondió
bien. La diferencia con las 204 filas de arriba es real: la copia local está en
otra rama. En la laptop, el modo local lee la rama que esté abierta.

### 5. Scripts de app-agentes-gratis

- `always-on/watchdog.ps1`: el parser de PowerShell 7.4.6 marcaba **5 errores de
  sintaxis** (`"$Name:"`), así que el script no corría. Después del arreglo: 0.
- `sync-tareas.ps1`: corrido dos veces con pwsh contra un repo falso. La tarea
  que llega en el `git pull` se baja una vez; después de que el watcher la mueve
  a `procesadas/`, la segunda corrida dice "Sin tareas nuevas" (antes la volvía
  a entregar cada 15 minutos).

### 6. Empaque

`pip wheel .` ahora incluye `mole_mcp_server.py` y el comando `mole-mcp`
(antes el comando apuntaba a un módulo que no se empaquetaba).

---

## 2026-11-24 — mole-mcp 0.1.0 (reporte original de Muse)

> Nota del 3-dic: la §5 ya no aplica (el repo `gonor98/mole-mcp` existe y es
> público), y el pipeline ya no tiene 128 filas en todas las ramas.

Fecha: 2026-11-24. Entorno: Python 3.12.3, paquete `mcp` 1.30.0
(`mcp>=1.12,<2`), VM Linux sin token de GitHub configurado.

### 1. Smoke test stdio — OK 6/6

Comando: `.venv/bin/python tests/test_smoke.py`

- Lista de herramientas: las 9 esperadas
  (`mole_status`, `estacion_repo_tree`, `estacion_read_file`,
  `estacion_pipeline_summary`, `estacion_outreach_status`,
  `estacion_search_code`, `workspace_list_files`, `workspace_read_file`,
  `workspace_note`).
- `mole_status`: repo por defecto `gonor98/estacion-ia`, token no
  configurado (correcto), workspace `/home/hatch/workspace/goals`.
- `workspace_list_files`: 74 archivos `.md` listados.
- `workspace_note`: nota escrita y verificada en el archivo temporal.
- `estacion_pipeline_summary` sin token: error claro (ver §3), sin datos
  inventados.
- `estacion_read_file` contra repo público `gonor98/opus-magna-write`:
  ruta HTTP verificada (ver §3).

Resultado: `SMOKE TEST OK: 6/6 comprobaciones pasaron`.

### 2. Transporte streamable-http — OK

Servidor arrancado con `--transport streamable-http --port 8765`.
Cliente MCP (`streamablehttp_client`) hizo initialize, listó las 9
herramientas y llamó `mole_status` correctamente.

Nota: en esta VM el cliente HTTP necesita las variables de proxy
desactivadas para `127.0.0.1` (ya está en `NO_PROXY`); en el ThinkPad de
Gonzalo no aplica.

### 3. Límite de peticiones anónimas de GitHub (hallazgo)

Sin token, la API de GitHub devuelve **403 rate limit exceeded** para la
IP compartida de esta VM (cuota anónima 60/h agotada). El servidor
distingue este caso del error de autenticación y responde:

> GitHub devolvió 403 por límite de peticiones (rate limit) para esta IP
> sin autenticar. Configura GITHUB_TOKEN para subir el límite a 5.000
> peticiones/hora.

Con `GITHUB_TOKEN` (fine-grained PAT, Contents: Read, solo
`gonor98/estacion-ia`) el límite sube a 5.000/h y el repo privado es
accesible. **Sin token no se puede probar el pipeline real desde esta VM.**

### 4. Pendiente de verificar con token

- `estacion_pipeline_summary` y `estacion_outreach_status` contra el
  `pipeline.csv` real (128 filas esperadas).
- `estacion_repo_tree` y `estacion_read_file` contra `estacion-ia`.
- `scripts/sync_pipeline_to_datos.py` de extremo a extremo.

### 5. Publicación en GitHub — BLOQUEADA

`create_repository` vía el conector de GitHub falla con:

> `403 Resource not accessible by integration` en `POST /user/repos`

El token de la GitHub App de Muse no tiene permiso para crear
repositorios en la cuenta. El repo `gonor98/mole-mcp` **no existe aún**.
Para publicar: crear el repo vacío en github.com (público, sin README
ni licencia) y luego subir con `github push-files` (ver `README.md`).
Todo el código está listo y probado en `~/workspace/mole-mcp/`.
