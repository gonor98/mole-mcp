<#
.SYNOPSIS
    Watchdog de los agentes del ThinkPad (Ollama, OpenClaw, Hermes).
    Comprueba cada X minutos si los puertos responden y reinicia lo que esté caído.
    Escribe todo en un archivo de log.

.DESCRIPTION
    - Puertos vigilados: Ollama :11434, OpenClaw :18789, Hermes :9119.
      CONFIRMA estos puertos en tu máquina antes de confiar en el script
      (netstat -ano | findstr 18789). Si cambian, actualiza las variables de abajo.
    - Las rutas de arranque NO están puestas como definitivas: son variables con
      valores de ejemplo entre < >. EDÍTALAS con tus rutas reales antes de usar el
      script. Si una ruta no está configurada, el watchdog solo avisa en el log
      y NO reinicia ese servicio (mejor no actuar a ciegas que romper algo).
    - Uso recomendado: una tarea en Task Scheduler que ejecute este script cada
      5 minutos (ver autostart.md). El script hace UNA ronda y termina; no se
      queda corriendo en bucle.

.NOTES
    Fecha: 2 dic 2026. Proyecto: agentes autónomos gratis (Gonzalo Acuña Nava).
    Requiere: Windows PowerShell 5.1 o PowerShell 7. Sin módulos externos.
#>

# ===================== CONFIGURACIÓN (EDITA ESTAS VARIABLES) =====================

# Dónde se escribe el log (carpeta que exista en tu máquina).
$LogPath = "$env:USERPROFILE\agentes\logs\watchdog.log"

# Tiempo máximo (segundos) esperando respuesta de un puerto antes de darlo por caído.
$TimeoutSeconds = 5

# --- Ollama ---
$OllamaPort       = 11434
$OllamaUrl        = "http://127.0.0.1:$OllamaPort/api/tags"   # /api/tags responde si Ollama vive
$OllamaStartCmd   = "<RUTA_A_OLLAMA>"   # Ejemplo: "C:\Users\<TU_USUARIO>\AppData\Local\Programs\Ollama\ollama.exe"
$OllamaStartArgs  = "serve"              # 'ollama serve' levanta el servidor

# --- OpenClaw ---
$OpenClawPort     = 18789
$OpenClawUrl      = "http://127.0.0.1:$OpenClawPort/"          # raíz del gateway
$OpenClawStartCmd = "<RUTA_A_OPENCLAW>" # Ejemplo: "C:\Users\<TU_USUARIO>\AppData\Roaming\npm\openclaw.cmd"
$OpenClawStartArgs= "gateway"            # AJUSTA al comando real con el que arrancas OpenClaw

# --- Hermes ---
$HermesPort       = 9119
$HermesUrl        = "http://127.0.0.1:$HermesPort/"           # raíz del dashboard
$HermesStartCmd   = "<RUTA_A_HERMES>"   # Ejemplo: "C:\ruta\a\hermes.exe"
$HermesStartArgs  = ""                   # AJUSTA al comando real con el que arrancas Hermes

# ===================== FIN DE LA CONFIGURACIÓN =====================

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "[$timestamp] $Message"
    try {
        $folder = Split-Path -Parent $LogPath
        if (-not (Test-Path $folder)) { New-Item -ItemType Directory -Path $folder -Force | Out-Null }
        Add-Content -Path $LogPath -Value $line -Encoding UTF8
    } catch {
        # Si no se puede escribir el log, al menos que se vea en consola.
        Write-Host $line
    }
    Write-Host $line
}

function Test-ServicePort {
    param([string]$Name, [string]$Url)
    try {
        $response = Invoke-WebRequest -Uri $Url -Method Get -TimeoutSec $TimeoutSeconds -UseBasicParsing -ErrorAction Stop
        Write-Log "$Name responde (HTTP $($response.StatusCode)). OK."
        return $true
    } catch {
        Write-Log "$Name NO responde en $Url ($($_.Exception.Message)). Lo marco como caído."
        return $false
    }
}

function Restart-ServiceIfConfigured {
    param([string]$Name, [string]$StartCmd, [string]$StartArgs)
    if ([string]::IsNullOrWhiteSpace($StartCmd) -or $StartCmd -like "*<*") {
        Write-Log "${Name}: ruta de arranque NO configurada (variable con <...>). No reinicio nada; configura la ruta en el script."
        return
    }
    if (-not (Test-Path $StartCmd)) {
        Write-Log "${Name}: la ruta de arranque no existe: $StartCmd. Revisa la configuración; no reinicio nada."
        return
    }
    try {
        Write-Log "${Name}: reiniciando con: $StartCmd $StartArgs"
        if ([string]::IsNullOrWhiteSpace($StartArgs)) {
            Start-Process -FilePath $StartCmd -WindowStyle Hidden
        } else {
            Start-Process -FilePath $StartCmd -ArgumentList $StartArgs -WindowStyle Hidden
        }
        Write-Log "${Name}: orden de reinicio enviada. Se comprobará en la próxima ronda (5 min)."
    } catch {
        Write-Log "${Name}: ERROR al intentar reiniciar: $($_.Exception.Message)"
    }
}

# ===================== RONDA DE VIGILANCIA =====================

Write-Log "--- Ronda del watchdog ---"

if (-not (Test-ServicePort -Name "Ollama"   -Url $OllamaUrl))   { Restart-ServiceIfConfigured -Name "Ollama"   -StartCmd $OllamaStartCmd   -StartArgs $OllamaStartArgs }
if (-not (Test-ServicePort -Name "OpenClaw" -Url $OpenClawUrl)) { Restart-ServiceIfConfigured -Name "OpenClaw" -StartCmd $OpenClawStartCmd -StartArgs $OpenClawStartArgs }
if (-not (Test-ServicePort -Name "Hermes"   -Url $HermesUrl))   { Restart-ServiceIfConfigured -Name "Hermes"   -StartCmd $HermesStartCmd   -StartArgs $HermesStartArgs }

Write-Log "--- Fin de la ronda ---"
