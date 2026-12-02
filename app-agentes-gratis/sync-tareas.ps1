# sync-tareas.ps1 — Baja las tareas nuevas de GitHub a la bandeja local
#
# Que hace: hace git pull del repo estacion-ia en tu ThinkPad y copia los
# archivos .md nuevos de Cerebro-IA\tareas a la bandeja local de OpenClaw
# (donde watcher-tareas.py los recoge).
#
# ANTES DE USARLO: edita las dos rutas de abajo.
#   $RepoPath  = carpeta donde clonaste estacion-ia en el ThinkPad
#   $InboxPath = bandeja local (por defecto la de OpenClaw)
#
# Para que corra solo cada 15 min: Programador de tareas de Windows ->
# Crear tarea basica -> Desencadenador cada 15 minutos -> Accion:
#   powershell.exe -File "C:\ruta\donde\guardaste\sync-tareas.ps1"
# La primera vez correlo a mano para comprobar que funciona.
#
# Requisitos: git instalado y el repo ya clonado con tus credenciales de
# GitHub en esta maquina (es tu maquina, aqui si van tus credenciales).

$RepoPath  = "C:\Users\jdavi\estacion-ia"
$InboxPath = "C:\Users\jdavi\.openclaw\workspace\inbox"

$LogFile = Join-Path $PSScriptRoot "sync-tareas.log"
function Log($msg) {
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $msg"
    Add-Content -Path $LogFile -Value $line
    Write-Host $line
}

if (-not (Test-Path $RepoPath)) {
    Log "ERROR: no existe el repo en $RepoPath. Edita `$RepoPath en el script."
    exit 1
}
if (-not (Test-Path $InboxPath)) {
    New-Item -ItemType Directory -Path $InboxPath -Force | Out-Null
}

$TareasDir = Join-Path $RepoPath "Cerebro-IA\tareas"
if (-not (Test-Path $TareasDir)) {
    Log "Aun no existe $TareasDir (no hay tareas pendientes). Nada que bajar."
    exit 0
}

git -C $RepoPath pull --ff-only 2>&1 | ForEach-Object { Log "git: $_" }

$copiadas = 0
Get-ChildItem -Path $TareasDir -Filter *.md | ForEach-Object {
    $destino = Join-Path $InboxPath $_.Name
    $yaProcesada = Test-Path (Join-Path $InboxPath "procesadas\$($_.Name)")
    if ((-not (Test-Path $destino)) -and (-not $yaProcesada)) {
        Copy-Item $_.FullName $destino
        Log "Nueva tarea bajada: $($_.Name)"
        $copiadas++
    }
}
if ($copiadas -eq 0) { Log "Sin tareas nuevas." }
