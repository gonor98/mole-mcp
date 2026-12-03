# Conectar mole a Hermes y OpenClaw (laptop de Gonzalo, Windows)

Hermes y OpenClaw **sí** son clientes MCP. En la laptop ya está probado con el
servidor `grupo-ia` (`Cerebro-IA/mcp_equipo.py`): Hermes lo tiene registrado en
su `config.yaml` bajo `mcp_servers:` y descubre sus herramientas (fuente:
`Cerebro-IA/ARQUITECTURA-IDEAL.md` §4 y §5 en estacion-ia). `mole` se registra
igual, al lado de `grupo-ia`, con el nombre `mole`.

Antes: instala mole-mcp y corre la prueba (`docs/connect-claude-code.md`,
pasos 1 y 2). Rutas que se usan aquí:

- mole-mcp: `C:\Users\jdavi\Documents\mole-mcp`
- estacion-ia: `C:\Users\jdavi\Documents\Estacion-IA-Nat`

## Para qué sirve cada servidor

| Servidor | Qué hace | Escribe |
|---|---|---|
| `grupo-ia` (ya existe) | Habla con el equipo de AI World: órdenes (`equipo_orden`, entra por `ordenes.encolar`), resumen del día, aprobaciones | Sí: encola órdenes |
| `mole` (este) | Lee estacion-ia: pipeline, leads, entregables, supresión, archivos | No (solo una nota local) |

Las órdenes al equipo siguen yendo por `grupo-ia`. `mole` es para consultar.

## Hermes

Archivo: `%LOCALAPPDATA%\hermes\config.yaml` (si tienes `HERMES_HOME`, la ruta
es la de esa variable). Primero un respaldo, como se hizo con `grupo-ia`:

```powershell
Copy-Item "$env:LOCALAPPDATA\hermes\config.yaml" "$env:LOCALAPPDATA\hermes\config.yaml.antes-mole"
notepad "$env:LOCALAPPDATA\hermes\config.yaml"
```

Dentro de `mcp_servers:` (donde ya está `grupo-ia`), agrega el bloque `mole`
con la misma sangría que `grupo-ia`:

```yaml
mcp_servers:
  grupo-ia:
    # ... lo que ya tienes, sin tocarlo ...
  mole:
    command: "C:\\Users\\jdavi\\Documents\\mole-mcp\\.venv\\Scripts\\python.exe"
    args: ["C:\\Users\\jdavi\\Documents\\mole-mcp\\server\\mole_mcp_server.py"]
    env:
      ESTACION_LOCAL_PATH: "C:\\Users\\jdavi\\Documents\\Estacion-IA-Nat"
      MOLE_NOTES_FILE: "C:\\Users\\jdavi\\Documents\\mole-notas.md"
```

Luego reinicia Hermes (cierra y abre la app, o `hermes gateway restart` si el
gateway corre). Las herramientas aparecen con el prefijo del servidor, igual
que `mcp_grupo-ia_equipo_orden`: por ejemplo `mcp_mole_mole_status` y
`mcp_mole_estacion_pipeline_summary`. Prueba en el chat de Hermes:
*"usa mcp_mole_mole_status y dime el modo"*.

Si Hermes no muestra las herramientas: `hermes doctor`, revisa la sangría del
YAML y que la ruta de `python.exe` exista. Si tu versión de Hermes no acepta
`env:` en `mcp_servers`, define `ESTACION_LOCAL_PATH` como variable de usuario
(`setx ESTACION_LOCAL_PATH "C:\Users\jdavi\Documents\Estacion-IA-Nat"`) y
reinicia Hermes.

## OpenClaw

OpenClaw lee servidores MCP de `C:\Users\jdavi\.openclaw\openclaw.json` en
`mcp.servers.<nombre>` (misma forma que el snippet de `grupo-ia` en
`ARQUITECTURA-IDEAL.md` §4). Agrega `mole` dentro de `"mcp": {"servers": {...}}`:

```json
{
  "mcp": {
    "servers": {
      "mole": {
        "command": "C:\\Users\\jdavi\\Documents\\mole-mcp\\.venv\\Scripts\\python.exe",
        "args": ["C:\\Users\\jdavi\\Documents\\mole-mcp\\server\\mole_mcp_server.py"],
        "env": {
          "ESTACION_LOCAL_PATH": "C:\\Users\\jdavi\\Documents\\Estacion-IA-Nat",
          "MOLE_NOTES_FILE": "C:\\Users\\jdavi\\Documents\\mole-notas.md"
        }
      }
    }
  }
}
```

Valida y reinicia:

```powershell
openclaw config validate
openclaw doctor
openclaw gateway restart
```

Si `config validate` rechaza la forma (OpenClaw cambia seguido), usa la que
muestre su error o `docs.openclaw.ai`; el `command`, `args` y `env` no cambian.

## Variables (comunes a los dos)

| Variable | Obligatoria | Valor en la laptop |
|---|---|---|
| `ESTACION_LOCAL_PATH` | Sí (modo local) | `C:\Users\jdavi\Documents\Estacion-IA-Nat` |
| `MOLE_NOTES_FILE` | No | `C:\Users\jdavi\Documents\mole-notas.md` (fuera del repo) |
| `MOLE_WORKSPACE_ROOT` | No | Una carpeta dedicada; no apuntes a todo `Documents` |
| `GITHUB_TOKEN` | Solo modo GitHub | Fine-grained, Contents: Read, solo `gonor98/estacion-ia`; nunca en un archivo que se suba a Git |

## Límites

- `mole` es de solo lectura sobre estacion-ia. La única escritura es
  `workspace_note`, que añade una línea a `mole-notas.md`.
- No envía correos, mensajes ni publicaciones; tampoco aprueba nada. Lo que un
  agente prepare con estos datos se queda en borrador hasta el clic de Gonzalo
  o Nat.
- En modo local se lee la rama que esté abierta en `Estacion-IA-Nat`.
