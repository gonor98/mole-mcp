# Conectar mole a Claude Code (laptop de Gonzalo, Windows)

Resultado: en cada sesión de Claude Code aparece el servidor `mole` con 12
herramientas de solo lectura sobre estacion-ia, en **modo local** (lee
`C:\Users\jdavi\Documents\Estacion-IA-Nat` directo del disco, sin token).

Rutas que usa esta guía (cámbialas si las tuyas son otras):

| Qué | Ruta |
|---|---|
| Clon de estacion-ia (ya existe) | `C:\Users\jdavi\Documents\Estacion-IA-Nat` |
| Clon de mole-mcp (nuevo, **fuera** de Estacion-IA-Nat) | `C:\Users\jdavi\Documents\mole-mcp` |
| Archivo de notas (fuera de Estacion-IA-Nat) | `C:\Users\jdavi\Documents\mole-notas.md` |

## 1. Bajar e instalar (una vez, PowerShell)

```powershell
cd C:\Users\jdavi\Documents
git clone https://github.com/gonor98/mole-mcp.git
cd mole-mcp
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## 2. Probar antes de conectar (1 minuto)

```powershell
$env:ESTACION_LOCAL_PATH = "C:\Users\jdavi\Documents\Estacion-IA-Nat"
.venv\Scripts\python scripts\probar_conexion.py
```

Debe terminar en `TODO OK`: arranca el servidor por stdio y por HTTP local,
llama cada herramienta de lectura y comprueba que `.env` y rutas con `..` se
niegan. `mole_status` debe decir `modo=local filtro=git: solo archivos versionados`.

## 3. Registrar en Claude Code (un solo comando)

```powershell
claude mcp add mole --scope user --env ESTACION_LOCAL_PATH=C:\Users\jdavi\Documents\Estacion-IA-Nat --env MOLE_NOTES_FILE=C:\Users\jdavi\Documents\mole-notas.md -- C:\Users\jdavi\Documents\mole-mcp\.venv\Scripts\python.exe C:\Users\jdavi\Documents\mole-mcp\server\mole_mcp_server.py
```

- `--scope user`: queda disponible en todos tus proyectos (como `grupo-ia`).
- Todo lo que va después de `--` es el comando que arranca el servidor. Se usa
  el `python.exe` del `.venv` para no depender del Python global.
- Si prefieres el Python global: `pip install -r requirements.txt` sin venv y
  cambia la ruta por `python`.

Comprobar:

```powershell
claude mcp get mole
claude mcp list
```

Dentro de Claude Code: `/mcp` debe mostrar `mole` conectado. Prueba:
*"usa mole_status y luego estacion_outreach_status"*.

### Alternativa: por proyecto (`.mcp.json`)

Si solo lo quieres en un proyecto, crea `.mcp.json` en la raíz de ese proyecto
(no lo subas a Git si contiene rutas de tu máquina):

```json
{
  "mcpServers": {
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
```

### Alternativa: plugin

El repo trae `.claude-plugin/plugin.json` (servidor `mole`) y la skill
`skills/mole-mcp/SKILL.md`. El plugin lee `ESTACION_LOCAL_PATH` de tus
variables de usuario de Windows, así que antes defínela una vez:

```powershell
setx ESTACION_LOCAL_PATH "C:\Users\jdavi\Documents\Estacion-IA-Nat"
```

(Abre una terminal nueva después de `setx`.) No uses las dos rutas a la vez:
o `claude mcp add`, o el plugin.

## 4. Modo GitHub (solo si algún día no tienes el clon)

Quita `ESTACION_LOCAL_PATH` y pasa un token de solo lectura:

1. https://github.com/settings/personal-access-tokens/new → Fine-grained →
   repositorio solo `gonor98/estacion-ia` → **Contents: Read** → 90 días.
2. `claude mcp add mole --scope user --env GITHUB_TOKEN=<tu-token> -- ...`
   (el token queda en tu `~/.claude.json`, en tu máquina; nunca en el chat ni
   en GitHub).

En la laptop no hace falta: el modo local es más rápido, no gasta cupo y no
necesita token.

## 5. Qué puede hacer Claude Code con mole

- `estacion_outreach_status`: cómo va el pipeline antes de preparar un lote.
- `estacion_leads_summary`: qué leads de ndg están en borrador y con qué puntaje.
- `estacion_recent_deliverables` (`days=7`, `area="03-Agencia-Web-y-Diseno"`):
  qué se entregó esta semana.
- `estacion_suppression_check`: si un correo rebotó o pidió no ser contactado.
- `estacion_read_file`, `estacion_search_code`: leer y buscar en el repo.
- `workspace_note`: dejar una nota con fecha en `mole-notas.md`.

Nada de esto envía ni publica: los borradores van a Aprobaciones y el clic
final es tuyo o de Nat.

## 6. Problemas comunes

| Síntoma | Causa probable |
|---|---|
| `mole` no aparece en `/mcp` | Ruta mal escrita en el comando; corre `claude mcp get mole` |
| `mole_status` dice `modo: github` y `error_local` | `ESTACION_LOCAL_PATH` apunta a una carpeta que no existe |
| `filtro_local` dice `lista de bloqueo (sin git...)` | `git` no está en el PATH del proceso; funciona, pero con lista de bloqueo en vez de "solo versionado" |
| "no está versionado en Git" | Es un archivo nuevo sin commit o ignorado (`.gitignore`); por diseño no se sirve |
| `workspace_*` dice que no existe el workspace | Define `MOLE_WORKSPACE_ROOT` con `--env` o ignora esas dos herramientas |
| `workspace_note` dice "solo lectura" | `MOLE_NOTES_FILE` está dentro de Estacion-IA-Nat; ponlo fuera |
