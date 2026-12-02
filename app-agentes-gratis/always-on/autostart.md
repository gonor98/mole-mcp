# Autostart: tareas programadas en Task Scheduler (Windows)

**Fecha:** 2 dic 2026. **Objetivo:** que Ollama, OpenClaw, Hermes, el sincronizador de
tareas y el watchdog arranquen solos al encender el ThinkPad (o al iniciar sesión) y se
reintenten si fallan, sin que Gonzalo tenga que abrir ventanas a mano cada mañana.

> Task Scheduler (`taskschd.msc`) viene con Windows. No hay que instalar nada.
> Todas las rutas entre `< >` son ejemplos: pon tus rutas reales.

## 1. Conceptos que hay que entender antes de crear nada

| Concepto | Qué significa | Qué elegir aquí |
|---|---|---|
| **Desencadenador "Al iniciar sesión"** | La tarea corre cuando un usuario inicia sesión | Para Ollama, OpenClaw y Hermes: es lo más simple y lo que se recomienda al inicio |
| **Desencadenador "Al arrancar el sistema"** | La tarea corre al arrancar Windows, sin esperar a que nadie inicie sesión | Solo si el ThinkPad debe trabajar sin sesión iniciada. Exige la opción de abajo |
| **"Ejecutar tanto si el usuario ha iniciado sesión como si no"** | La tarea corre en segundo plano, sin ventana, aunque nadie haya iniciado sesión | Necesaria para el modo "al arrancar el sistema". Implicaciones: la tarea corre sin escritorio visible (los programas con ventana pueden fallar o no mostrarse), y Windows guarda la contraseña del usuario para ejecutarla. **Si un programa necesita ver su ventana (Hermes dashboard), mejor "al iniciar sesión"** |
| **"Ejecutar con los privilegios más altos"** | La tarea corre como administrador | Márcalo solo si el programa lo necesita (p. ej. para abrir puertos o escribir en carpetas protegidas). Ollama/OpenClaw/Hermes normalmente no lo necesitan |
| **Reintento ("Si la tarea falla, reiniciar cada…")** | Si el programa se cierra con error, Task Scheduler lo vuelve a intentar | Poner **cada 1 minuto, hasta 3 intentos** (o "hasta 3 veces"). No pongas reintentos infinitos: si algo está mal configurado, llenarías el log de intentos |
| **"Detener la tarea si se ejecuta más de…"** | Mata la tarea si dura más de X | **No lo marques** para servicios que deben vivir siempre (Ollama, gateways). Solo tiene sentido para el watchdog (que debe durar segundos) |
| **Condición "Iniciar solo si el equipo está con corriente alterna"** | No arranca con batería | **Desmárcala.** El ThinkPad es el hub y debe arrancar sus servicios aunque esté con batería (y el cargador debería estar siempre conectado de todos modos) |
| **"Si la tarea ya se está ejecutando…"** | Qué hacer si el desencadenador se repite | **"No iniciar una nueva instancia"** para los servicios (evita dos Ollama). Para el watchdog: **"Detener la instancia existente"** no; mejor "No iniciar una nueva instancia" también |

## 2. Tareas a crear (5 en total)

### Tarea 1 — Ollama (al iniciar sesión)

- **Nombre:** `Agentes - Ollama`
- **Desencadenador:** Al iniciar sesión (tu usuario).
- **Acción:** Iniciar un programa.
  - Programa: `<RUTA_A_OLLAMA>\ollama.exe` (p. ej. `C:\Users\<TU_USUARIO>\AppData\Local\Programs\Ollama\ollama.exe`)
  - Argumentos: `serve`
  - Iniciar en: carpeta donde quieras que escriba sus archivos (p. ej. `C:\Users\<TU_USUARIO>`).
- **Condiciones:** desmarcar "Iniciar solo si el equipo está con corriente alterna".
- **Configuración:** "Si la tarea falla, reiniciar cada 1 minuto, hasta 3 intentos";
  "Si la tarea ya se está ejecutando: no iniciar una nueva instancia".
- **Nota:** Ollama también puede instalarse como servicio con su propio instalador; si ya
  corre como servicio de Windows, esta tarea sobra. Comprueba primero si `ollama` ya
  responde tras reiniciar sin esta tarea.

### Tarea 2 — OpenClaw gateway (al iniciar sesión)

- **Nombre:** `Agentes - OpenClaw`
- **Desencadenador:** Al iniciar sesión, con **retraso de 30 segundos** (para que Ollama
  ya esté arriba: OpenClaw necesita el modelo local).
- **Acción:** Iniciar un programa.
  - Programa: `<RUTA_A_OPENCLAW>` (el comando con el que arrancas el gateway; p. ej.
    `C:\Users\<TU_USUARIO>\AppData\Roaming\npm\openclaw.cmd`).
  - Argumentos: `gateway` (ajusta al comando real).
  - Iniciar en: la carpeta de tu configuración de OpenClaw.
- **Condiciones y reintentos:** igual que la Tarea 1.

### Tarea 3 — Hermes (al iniciar sesión)

- **Nombre:** `Agentes - Hermes`
- **Desencadenador:** Al iniciar sesión, con **retraso de 1 minuto**.
- **Acción:** Iniciar un programa con la ruta real de Hermes y sus argumentos.
- **Condiciones y reintentos:** igual que la Tarea 1.
- **Nota:** el dashboard de Hermes tiene ventana; por eso va "al iniciar sesión" y no
  "al arrancar el sistema" sin sesión.

### Tarea 4 — Sincronizador de tareas (cada 15 minutos)

- **Nombre:** `Agentes - Sync tareas (15 min)`
- **Desencadenador:** Al iniciar sesión + **repetir cada 15 minutos, indefinidamente**.
  (O un desencadenador "Al iniciar sesión" con repetición en la pestaña
  Desencadenadores → Editar → "Repetir la tarea cada 15 minutos".)
- **Acción:** Iniciar un programa:
  - Programa: `powershell.exe`
  - Argumentos: `-ExecutionPolicy Bypass -File "<RUTA>\sync-tareas.ps1"` (el script ya
    existe en `app-agentes-gratis/sync-tareas.ps1`; pon su ruta real en el ThinkPad).
- **Configuración:** "Si la tarea ya se está ejecutando: no iniciar una nueva instancia"
  (un `git pull` no debe solaparse con otro).

### Tarea 5 — Watchdog (cada 5 minutos)

- **Nombre:** `Agentes - Watchdog (5 min)`
- **Desencadenador:** Al iniciar sesión + **repetir cada 5 minutos, indefinidamente**.
- **Acción:** Iniciar un programa:
  - Programa: `powershell.exe`
  - Argumentos: `-ExecutionPolicy Bypass -File "<RUTA>\watchdog.ps1"`
- **Configuración:** "Detener la tarea si se ejecuta más de 5 minutos" (una ronda debe
  durar segundos; si se cuelga, que no bloquee la siguiente ronda). "Si la tarea ya se
  está ejecutando: no iniciar una nueva instancia".

## 3. Crearlas por interfaz (paso a paso, una vez)

1. Pulsa `Win + R`, escribe `taskschd.msc`, Enter.
2. Panel derecho → **Crear tarea** (no "Crear tarea básica": la básica no deja poner
   reintentos ni "ejecutar sin sesión").
3. Pestaña **General**: nombre, descripción, "Ejecutar solo cuando el usuario haya
   iniciado sesión" (salvo que quieras el modo sin sesión, ver §4).
4. Pestaña **Desencadenadores** → Nuevo → elige el desencadenador y el retraso/repetición.
5. Pestaña **Acciones** → Nuevo → "Iniciar un programa" → programa + argumentos.
6. Pestaña **Condiciones**: desmarcar "Iniciar solo si el equipo está con corriente
   alterna" y "Detener si el equipo cambia a batería".
7. Pestaña **Configuración**: marcar reintentos (1 min, 3 intentos) y "No iniciar una
   nueva instancia".
8. Aceptar. Si pide contraseña, es la de tu usuario de Windows.

## 4. Modo "sin iniciar sesión" (opcional, avanzado)

Si quieres que el ThinkPad trabaje tras un reinicio **sin que nadie inicie sesión**
(p. ej. tras un reinicio de Windows Update de madrugada):

1. En cada tarea, General → **"Ejecutar tanto si el usuario ha iniciado sesión como si
   no"** + "Ejecutar con los privilegios más altos" solo si hace falta.
2. Desencadenador: **"Al arrancar el sistema"** en lugar de "Al iniciar sesión".
3. **Implicaciones que hay que conocer:**
   - Los programas corren **sin ventana visible**. Un gateway que escribe en consola
     sigue funcionando, pero no verás su ventana. Los logs (archivo) son la única forma
     de saber qué pasa.
   - Hermes y su dashboard pueden no funcionar bien sin sesión (la pestaña Chat ya no
     funciona en Windows nativo sin WSL2; el resto del dashboard es web y debería
     servir, pero verifícalo).
   - Windows guarda tu contraseña para ejecutar la tarea. Si cambias la contraseña de
     Windows, hay que actualizar las tareas.
   - El inicio de sesión automático es una alternativa más simple (ver §5), pero menos
     segura: cualquiera que encienda el portátil entra en tu sesión.
4. **Recomendación:** empieza con "al iniciar sesión" (simple y visible). Cambia a este
   modo solo si los reinicios nocturnos te dejan sin agentes por la mañana.

## 5. Inicio de sesión automático (alternativa simple, con riesgo)

Windows puede iniciar sesión solo al arrancar (sin pedir contraseña). Así las tareas "al
iniciar sesión" corren sin que nadie toque el teclado. Se configura con `netplwiz`
(desmarcar "Los usuarios deben escribir su nombre y contraseña para usar el equipo") o
con el registro. **Riesgo:** quien encienda o robe el portátil entra directo en tu
sesión, con tus cuentas abiertas. Para un hub que vive en casa y con disco cifrado
(BitLocker) puede aceptarse; para un portátil que viaja, no. Decide Gonzalo.

## 6. Comandos útiles (PowerShell, como administrador)

```powershell
# Ver las tareas creadas
Get-ScheduledTask -TaskName "Agentes*"

# Ver el último resultado de una tarea (0 = bien)
Get-ScheduledTask -TaskName "Agentes - Ollama" | Get-ScheduledTaskInfo

# Ejecutar una tarea a mano (para probar)
Start-ScheduledTask -TaskName "Agentes - Ollama"

# Ver si los puertos responden
Test-NetConnection -ComputerName 127.0.0.1 -Port 11434
Test-NetConnection -ComputerName 127.0.0.1 -Port 18789
Test-NetConnection -ComputerName 127.0.0.1 -Port 9119

# Energía: que nunca se suspenda con corriente
powercfg /change standby-timeout-ac 0
powercfg /change hibernate-timeout-ac 0
powercfg /change monitor-timeout-ac 10
```

## 7. Errores típicos

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| La tarea dice "Correcto (0x0)" pero el programa no está corriendo | La ruta o los argumentos están mal, o el programa se cerró al instante | Mira el Historial de la tarea y el log del programa; ejecuta el comando a mano en una terminal para ver el error |
| "El usuario no tiene permiso" / 0x80070005 | La tarea quiere correr sin sesión o como administrador sin tenerlo | Revisa la pestaña General; prueba primero con "solo cuando el usuario haya iniciado sesión" |
| El servicio arranca pero se cae a los pocos minutos | Falta una dependencia (p. ej. OpenClaw sin Ollama arriba) | Sube el retraso del desencadenador; el watchdog lo reiniciará, pero mejor arreglar el orden |
| Tras Windows Update nada arranca | Windows pidió iniciar sesión o cambió algo | Inicia sesión, abre el checklist (`checklist-siempre-prendido.md`) y verifica |
| Dos instancias del mismo servicio | La tarea se disparó dos veces | Poner "No iniciar una nueva instancia" y, si persiste, mirar si el programa ya es un servicio de Windows |
