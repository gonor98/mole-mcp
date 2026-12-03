# sync-tareas.ps1 — Baja las tareas nuevas de GitHub a la bandeja local
#
# Que hace: git pull del repo estacion-ia en tu laptop y copia los .md NUEVOS
# de Cerebro-IA\tareas a la bandeja local de OpenClaw (donde
# watcher-tareas.py los recoge). Cada tarea se baja UNA sola vez: el registro
# .bajadas.txt en la bandeja recuerda cuales ya se bajaron.
#
# OJO (revision 3-dic-2026, decision de Gonzalo): en estacion-ia las ordenes
# entran por ordenes.encolar (MCP grupo-ia, herramienta equipo_orden). Esta
# carpeta Cerebro-IA\tareas es un camino aparte que hoy no existe en el repo.
#
# Uso: ajusta las rutas (o pasalas como parametros) y corre:
#   powershell.exe -ExecutionPolicy Bypass -File "C:\ruta\sync-tareas.ps1"
#   powershell.exe -File sync-tareas.ps1 -RepoPath D:\otro\clon -InboxPath D:\bandeja
# Para que corra cada 15 min: ver always-on\autostart.md (Tarea 4).
#
# Requisitos: git instalado y el repo ya clonado con tus credenciales.

param(
    [string]$RepoPath  = "C:\Users\jdavi\Documents\Estacion-IA-Nat",
    [string]$InboxPath = "C:\Users\jdavi\.openclaw\workspace\inbox"
)

$LogFile = Join-Path $PSScriptRoot "sync-tareas.log"
function Log($msg) {
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $msg"
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
    Write-Host $line
}

if (-not (Test-Path $RepoPath)) {
    Log "ERROR: no existe el repo en $RepoPath. Pasa -RepoPath o edita el script."
    exit 1
}
if (-not (Test-Path $InboxPath)) {
    New-Item -ItemType Directory -Path $InboxPath -Force | Out-Null
}

# 1. Primero bajar cambios. (Antes se revisaba la carpeta ANTES del pull: si la
#    carpeta llegaba en ese pull, nunca se bajaba nada.)
git -C $RepoPath pull --ff-only 2>&1 | ForEach-Object { Log "git: $_" }

$TareasDir = Join-Path (Join-Path $RepoPath "Cerebro-IA") "tareas"
if (-not (Test-Path $TareasDir)) {
    Log "Aun no existe $TareasDir (no hay tareas pendientes). Nada que bajar."
    exit 0
}

# 2. Registro de lo ya bajado. (Antes se comparaba con procesadas\<nombre>,
#    pero el watcher guarda procesadas\<fecha>-<nombre>: nunca coincidia y la
#    misma tarea se volvia a entregar cada 15 minutos.)
$Registro = Join-Path $InboxPath ".bajadas.txt"
if (-not (Test-Path $Registro)) {
    # Primera vez con registro: anotar lo que el watcher ya proceso.
    foreach ($sub in @("procesadas", "fallidas")) {
        $dir = Join-Path $InboxPath $sub
        if (Test-Path $dir) {
            Get-ChildItem -Path $dir -Filter *.md -File | ForEach-Object {
                Add-Content -Path $Registro -Value ($_.Name -replace '^\d{8}-\d{6}-', '') -Encoding UTF8
            }
        }
    }
}
$yaBajadas = @{}
if (Test-Path $Registro) {
    Get-Content -Path $Registro -Encoding UTF8 | Where-Object { $_ } | ForEach-Object { $yaBajadas[$_] = $true }
}

$copiadas = 0
Get-ChildItem -Path $TareasDir -Filter *.md -File | ForEach-Object {
    if ($yaBajadas.ContainsKey($_.Name)) { return }
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $InboxPath $_.Name)
    Add-Content -Path $Registro -Value $_.Name -Encoding UTF8
    $yaBajadas[$_.Name] = $true
    Log "Nueva tarea bajada: $($_.Name)"
    $copiadas++
}
if ($copiadas -eq 0) { Log "Sin tareas nuevas." }
