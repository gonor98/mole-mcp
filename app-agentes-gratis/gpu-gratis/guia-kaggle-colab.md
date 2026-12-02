# Guía Kaggle + Colab: trabajos pesados por sesión

**Fecha:** 2 dic 2026. **Idea:** la GPU gratis no vive en el ThinkPad ni está siempre
prendida: se **pide prestada por sesiones**. Esta guía explica cómo correr un trabajo pesado
(fine-tuning ligero, inferencia por lotes) en Kaggle o en Colab, cómo subir y bajar los
resultados, y cómo decide el agente cuándo usar cada una.

**Límites que rigen esta guía** (ver `README.md` para las fuentes):
- Kaggle: ~30 h GPU/semana, sesión máx. 12 h, 2× T4 (16 GB c/u), 20 GB de disco guardado
  (`/kaggle/working`), sesión interactiva se detiene a los 20 min sin actividad.
- Colab gratis: sesión máx. 12 h, GPU T4 no garantizada, cuota semanal NO publicada,
  al cerrar el navegador la ejecución se detiene y la VM se borra. Prohibido usarlo como
  servidor, SSH o trabajador distribuido.

## 1. Cuándo usar cada una (regla de decisión del agente)

El agente (o Gonzalo) decide así, en este orden:

1. **¿El trabajo dura más de 12 h seguidas sin poder partirse en checkpoints?**
   → Ninguna de las dos sirve tal cual. Hay que partirlo en trozos con checkpoints, o no
   hacerlo gratis. Si no se puede partir, se descarta (o se paga).
2. **¿Necesita seguir corriendo con el navegador cerrado?** → **Kaggle** con
   "Save & Run All". Colab gratis no lo permite.
3. **¿Es un trabajo interactivo, de exploración, de menos de 1–2 h?** → **Colab** (arranque
   más rápido, Drive integrado).
4. **¿Kaggle dice que no hay GPU disponible o que la cuota semanal se acabó?**
   → Colab como respaldo, y viceversa.
5. **¿El trabajo es inferencia de un modelo pequeño (≤7B cuantizado) y cabe en CPU?**
   → Mejor en el ThinkPad con Ollama: no gasta cuota de nube.

**Presupuesto semanal orientador (Kaggle):** 30 h/semana = p. ej. 2 sesiones de 12 h + 1 de
6 h, o 5 sesiones de 6 h. La cuota se reinicia el sábado 00:00 UTC. Consulta el saldo real
con `kaggle quota` (CLI) o en Configuración de la cuenta; nunca asumas que quedan horas.

## 2. Requisitos previos (los crea Gonzalo, Mole no puede)

- **Kaggle:** cuenta en kaggle.com + **verificación por teléfono** (sin ella no se desbloquean
  la GPU ni el acceso a internet en los notebooks). Es la única credencial que pide Kaggle;
  no pide tarjeta.
- **Colab:** cuenta de Google (la misma de Gmail). No pide tarjeta ni verificación por
  teléfono. Los notebooks viven en Google Drive (15 GB gratis compartidos con Gmail y Fotos).
- En ambos casos: **nunca subas tokens, contraseñas ni claves de API a un notebook** que
  luego se comparta o se publique. Si un trabajo necesita una clave, pásala como variable de
  entorno o secreto del notebook y no la imprimas en la salida.

## 3. Kaggle, paso a paso

### 3.1. Crear el notebook con GPU

1. Entra a kaggle.com → **Create → New Notebook**.
2. En el panel **Settings** (derecha): **Accelerator → GPU T4 x2**, **Internet → On**.
3. Comprueba qué GPU te tocó en la primera celda:
   ```python
   !nvidia-smi
   ```
   Deben aparecer 2× Tesla T4 de 16 GB.
4. Comprueba tu cuota restante en **Settings** o con el CLI (`kaggle quota`).

### 3.2. Estructura recomendada del notebook

El notebook debe ser **re-ejecutable de principio a fin sin intervención**, porque se
lanzará con "Save & Run All". Orden sugerido:

```python
# Celda 1 — Instalar dependencias (fijar versiones)
#   Ejemplo: !pip install -q transformers peft accelerate datasets

# Celda 2 — Descargar datos y modelo base
#   Datos: súbelos como Dataset de Kaggle (reutilizable) o descárgalos por URL.
#   Modelo: descárgalo de Hugging Face Hub (es gratis descargar modelos).

# Celda 3 — Entrenamiento / inferencia por lotes, GUARDANDO CHECKPOINTS
#   Guarda cada checkpoint en /kaggle/working/ (es lo único que sobrevive).
#   Ejemplo: trainer.save_model("/kaggle/working/checkpoint-1000")

# Celda 4 — Guardar el resultado final en /kaggle/working/
#   Ejemplo: modelo final, .safetensors, CSV de resultados, reporte .md
```

**Reglas de supervivencia:**
- Todo lo que no esté en `/kaggle/working/` desaparece al terminar la sesión.
- Guarda checkpoints frecuentes: si la sesión se corta a las 12 h (o antes, por cola o
  error), reanudas desde el último checkpoint en la siguiente sesión.
- No dejes la sesión interactiva abierta sin trabajar: consume cuota aunque no corra nada
  (se detiene sola a los 20 min inactiva, pero esos 20 min cuentan).

### 3.3. Lanzar sin quedarte mirando ("Save & Run All")

1. Escribe el notebook completo con la GPU **apagada** mientras lo redactas (así no gastas
   cuota en pruebas de redacción).
2. Cuando esté listo: **Save Version → Save & Run All → Advanced Options → Run with GPU
   for this session**. El notebook corre como una sesión por lotes y puedes cerrar el
   navegador: sigue corriendo hasta 12 h.
3. **Programa re-ejecuciones:** Kaggle permite programar un notebook para que se re-ejecute
   a diario, semanal o mensualmente (útil para un trabajo por lotes recurrente).
4. Cancela sesiones por lotes viejas si subiste una versión nueva: un mismo notebook puede
   tener varias sesiones corriendo a la vez y cada una gasta cuota.

### 3.4. Bajar los resultados

- **Desde la web:** en la página del notebook, **Output → Download** descarga
  `/kaggle/working/` como archivo.
- **A GitHub / Drive:** súbelo desde el notebook con la API de Kaggle o con `git` (si el
  resultado cabe), o descárgalo al ThinkPad y súbelo a `estacion-ia` como cualquier archivo.
- **Como Dataset de Kaggle:** publica el resultado como dataset privado para reutilizarlo
  en la siguiente sesión sin volver a subirlo.

## 4. Colab, paso a paso

### 4.1. Crear el notebook con GPU

1. Entra a colab.research.google.com → **New notebook**.
2. **Runtime → Change runtime type → Hardware accelerator → T4 GPU**.
3. Comprueba la GPU:
   ```python
   !nvidia-smi
   ```
4. Si dice "You cannot currently connect to a GPU due to usage limits": se acabó tu
   asignación gratuita por ahora (Google no dice por cuánto tiempo; los usuarios reportan
   de un día a cinco). Sigue con CPU o pasa a Kaggle.

### 4.2. Guardar resultados (Drive es obligatorio)

En Colab **nada sobrevive** a la sesión salvo lo que guardes en Drive. Primera celda:

```python
from google.colab import drive
drive.mount('/content/drive')
# Guarda TODO el resultado bajo /content/drive/MyDrive/<carpeta-del-proyecto>/
# Checkpoints frecuentes, igual que en Kaggle.
```

- El disco de la VM (~35–78 GB, efímero) se borra al terminar la sesión.
- No guardes miles de archivos sueltos en la raíz de Drive: `drive.mount()` puede fallar
  con más de ~10.000 elementos en una carpeta (lo dice el propio FAQ).
- No cierres el navegador esperando que siga: en el tier gratis la ejecución se detiene
  y la VM se elimina poco después.

### 4.3. Qué no hacer en Colab (prohibido por Google)

- No alojar un servidor web, API, bot de Telegram ni gateway de agente.
- No abrir SSH ni escritorio remoto; no usar la VM como trabajador distribuido.
- No minar criptomonedas, no torrents, no proxies.
- No crear varias cuentas para saltarse los límites.
- Todo esto está en el FAQ oficial ("Which activities are restricted in Colab?") y puede
  terminar la sesión sin aviso.

## 5. Cómo decide el agente cuándo usar la nube (para implementarlo en OpenClaw/Hermes)

Cuando el agente recibe un trabajo pesado, sigue este árbol. (Es lógica de decisión, no
código: la implementación depende del agente y se hará en su configuración.)

```
1. ¿Cabe en el ThinkPad (Ollama CPU, modelo ≤8B, tarea corta)?
     SÍ → ThinkPad. NO → 2.
2. ¿Dura >12 h sin checkpoints posibles?
     SÍ → Rechazar o partir el trabajo; avisar a Gonzalo. NO → 3.
3. ¿Necesita correr con el navegador cerrado o re-ejecutarse solo?
     SÍ → Kaggle (Save & Run All / programado). NO → 4.
4. ¿Kaggle tiene cuota y GPU disponible?
     SÍ → Kaggle. NO → 5.
5. ¿Colab tiene GPU disponible?
     SÍ → Colab (con guardado en Drive). NO → avisar a Gonzalo: "sin GPU hoy,
          reintento mañana o con la cuota del sábado".
6. Al terminar: el resultado vuelve al ThinkPad (descarga) o a GitHub/Drive,
   y el agente avisa por Telegram con el resumen y el enlace al archivo.
```

**Registro:** cada trabajo en la nube debe anotar fecha, servicio, horas gastadas y
resultado (p. ej. en una línea de la bitácora del proyecto), para no quemar la cuota
semanal sin darse cuenta.

## 6. Qué se puede correr y qué no (orientativo, con T4 16 GB)

| Trabajo | ¿Cabe en 2× T4 (Kaggle)? | ¿Cabe en 1× T4 (Colab)? |
|---|---|---|
| Inferencia por lotes con modelos ≤8B (cuantizados) | Sí | Sí |
| LoRA / QLoRA de un 7B con lotes pequeños | Sí (el caso típico) | Sí, con paciencia |
| Fine-tuning completo de un 7B | No en 12 h en general; solo con checkpoints y varias sesiones | No |
| Modelos de 13B con QLoRA, lote 1, gradient checkpointing | Al límite; probar | Al límite; probar |
| Entrenamiento desde cero de un modelo grande | No | No |
| Servidor / bot / agente 24/7 | **No: prohibido por diseño** | **No: prohibido por el FAQ** |

> Estas filas son orientativas (dependen del modelo, la longitud de contexto y el lote).
> La prueba real es `nvidia-smi` + un run corto antes de lanzar las 12 h.
