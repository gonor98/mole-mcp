---
name: mole-mcp
description: Lee la Estación IA (repo estacion-ia) con el servidor MCP "mole": pipeline.csv, leads de la agencia, entregables recientes, lista de no contactar, archivos y búsqueda, más notas locales. Úsala antes de preparar borradores o reportes. Solo lectura; no envía nada.
---

# mole — lectura de la Estación IA

El servidor MCP `mole` (repo `gonor98/mole-mcp`) expone estacion-ia como
herramientas de solo lectura. Empieza siempre con `mole_status`: dice si está
en modo **local** (lee el clon de la laptop, sin token) o **GitHub**.

## Herramientas

| Herramienta | Para qué |
|---|---|
| `mole_status` | Modo, filtro activo, token sí/no, workspace y notas |
| `estacion_repo_tree` / `estacion_read_file` | Navegar y leer archivos de texto de estacion-ia |
| `estacion_pipeline_summary` / `estacion_outreach_status` | Pipeline por etapa, estado y canal; cobrados; esperan clic |
| `estacion_leads_summary` | Leads de ndg por estado, municipio y puntaje |
| `estacion_recent_deliverables` | Entregables que cambiaron en los últimos N días (filtra por `area`) |
| `estacion_suppression_check` | Revisa correos contra `supresion.csv` antes de un borrador |
| `estacion_search_code` | Buscar texto (confiable en modo local; en GitHub un vacío no prueba nada) |
| `workspace_list_files` / `workspace_read_file` | Archivos del workspace local |
| `workspace_note` | Una línea con fecha en el archivo de notas (única escritura) |

## Reglas

- Solo lectura. Nada de este servidor envía, publica ni escribe en
  estacion-ia. Los borradores van a Aprobaciones y el clic final es de
  Gonzalo o Nat.
- Antes de redactar a un correo nuevo, pásalo por `estacion_suppression_check`.
- Nunca pidas ni muestres tokens, contraseñas ni contenido de `.env`; el
  servidor tampoco los sirve.
- Precios, flete y stock de Estrublock/SG Materiales solo salen de
  `02-Estrublock-Ventas-Material/datos/` (léelos con `estacion_read_file`).
- Las órdenes al equipo de AI World no van por aquí: van por el MCP
  `grupo-ia` (`equipo_orden`), que entra por `ordenes.encolar`.
