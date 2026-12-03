# Proveedores gratis para OpenClaw — snippets listos para pegar

> Fecha: **2 de diciembre de 2026**. Complementa `planes-gratis.md`.
> **Corregido el 3-dic-2026** (Mistral fuera, Gemini 2.5 redirigido, SambaNova,
> Cloudflare, OpenRouter sin compra, Groq 8K tokens/min). Fuente: `Cerebro-IA/RADAR-IA-2026-11-29.md` y `Cerebro-IA/radar/hallazgos-2026-11-29.json` (estacion-ia).
>
> Cómo usar: copia cada bloque `"<nombre>": {...}` dentro de
> `models.providers` en `openclaw.json` (el del paquete
> `~/workspace/agentes-autonomos-staging/openclaw-agente/openclaw.json`).
> Sustituye SOLO los valores `TU_...` por la key real, en el ThinkPad, nunca en
> GitHub ni en el chat. Después de pegar: `openclaw config validate && openclaw doctor`.
>
> Formato de los snippets: el paquete de OpenClaw ya usa `"api": "ollama"` para
> el proveedor local. Para los proveedores OpenAI-compatibles se usa
> `"api": "openai"` con su `baseUrl` (es el tipo genérico de OpenClaw para
> endpoints compatibles con la API de OpenAI). Si `openclaw config validate`
> rechaza `"api": "openai"`, consulta `docs.openclaw.ai` para el nombre exacto
> del tipo de proveedor en la versión instalada: el `baseUrl` y el `apiKey`
> son los mismos.
>
> **Solo se incluyen los APTOS y APTOS CON PEROS.** Los DESCARTADOS
> (Hugging Face, Together, Fireworks, Chutes) NO tienen snippet.

## Orden de prioridad recomendado

Criterio: 1) que no dependa de internet ni de un tercero (local primero),
2) velocidad de respuesta, 3) límite diario, 4) calidad del modelo.

| # | Proveedor | Por qué en ese lugar | Límite clave |
|---|---|---|---|
| 1 | **Ollama local** (ya configurado) | Siempre gratis, sin API, sin internet, datos en casa. Lento en CPU (i5), pero nunca se acaba ni se cae por un 429 | Sin límite |
| 2 | **Groq** | El más rápido (cientos de tokens/s) y 1.000 req/día en gpt-oss-120b. Ideal para respuestas cortas y tool calling | 30 RPM / 1.000 RPD / 8K TPM / 200K TPD |
| 3 | **Google Gemini** | `gemini-3.5-flash-lite` como caballo de batalla y contexto de 1M tokens; `gemini-3.8-flash` / `gemini-4-hydrogen` solo para lo difícil (20 req/día) | 10 RPM / ~500 RPD (Flash-Lite, observado) |
| 4 | **GitHub Models** | Sin tarjeta, Gonzalo ya tiene cuenta (gonor98). Cupo bajo pero acceso a GPT/Llama/DeepSeek para comparar | Low: 15 RPM / 150 RPD |
| 5 | **NVIDIA NIM** | 40 RPM, muchos modelos grandes gratis; bueno para tareas pesadas puntuales | 40 RPM (límite diario no publicado) |
| 6 | **OpenRouter :free** | Un solo endpoint, muchos modelos; solo 50 req/día (no se compran créditos: regla $0) | 20 RPM / 50 RPD |
| 7 | **Cohere** | Solo para embeddings/rerank en un pipeline RAG; no como cerebro (API propia, 1.000 llamadas/mes, no comercial) | 1.000 llamadas/mes |
| 8 | **SambaNova** | Reserva para probar gpt-oss-120b/Gemma; 20 req/día lo dejan fuera del uso diario | 20 RPD por modelo |
| 9 | **Cloudflare Workers AI** | Reserva de emergencia; cupo en neuronas muy pequeño para un agente conversacional | 10.000 neuronas/día |
| 10 | **Cerebras / Pollinations** | Cerebras solo si su consola no pide tarjeta; Pollinations es lentísimo (1 req/45 s). **Mistral: DESCARTADO** (sin API gratis desde nov 2026) | Ver `planes-gratis.md` |

## 1. Ollama local (ya existe — no tocar)

```json
"ollama": {
  "api": "ollama",
  "apiKey": "ollama-local",
  "baseUrl": "http://127.0.0.1:11434",
  "timeoutSeconds": 300
}
```

`baseUrl` SIN `/v1` (con `/v1` se rompe el tool calling). `apiKey` es un
marcador literal, no una clave real.

## 2. Groq — APTO

```json
"groq": {
  "api": "openai",
  "apiKey": "TU_API_KEY_GROQ",
  "baseUrl": "https://api.groq.com/openai/v1",
  "timeoutSeconds": 120
}
```

- Modelos a usar: `openai/gpt-oss-120b` (razonamiento, el mejor gratis aquí),
  `openai/gpt-oss-20b` (rápido y barato en tokens), `qwen/qwen3.8-27b`.
- NO usar `llama-3.3-70b-versatile` ni `llama-3.1-8b-instant`: pasaron a
  Enterprise el 16 ago 2026 y ya no responden en el free tier.
- Registro: https://console.groq.com/ (solo email, sin tarjeta).

## 3. Google Gemini — APTO

```json
"gemini": {
  "api": "openai",
  "apiKey": "TU_API_KEY_GEMINI",
  "baseUrl": "https://generativelanguage.googleapis.com/v1beta/openai/",
  "timeoutSeconds": 180
}
```

- Modelos a usar (corregido 3-dic): `gemini-3.5-flash-lite` (10 RPM / ~500 req/día
  observados, el caballo de batalla), `gemini-3.1-flash-lite` (igual cupo),
  `gemini-3.8-flash` y `gemini-4-hydrogen` (solo 20 req/día: para lo difícil).
  **No usar `gemini-2.5-flash` ni `gemini-2.5-pro`:** desde el 1-dic-2026 Google los
  redirige solos a 3.5 Flash-Lite y 3.8 Flash. Verificar el límite real en AI
  Studio (Google no publica tabla). Fuente: `Cerebro-IA/RADAR-IA-2026-11-29.md` y `Cerebro-IA/radar/hallazgos-2026-11-29.json` (estacion-ia).
- El endpoint OpenAI-compatible es oficial de Google
  (https://ai.google.dev/gemini-api/docs/openai). Nota: es beta; si el tool
  calling falla, probar con el provider nativo de Gemini de OpenClaw.
- Registro: https://aistudio.google.com/apikey (cuenta de Google, sin tarjeta).
- Aviso: en el free tier Google puede usar los prompts para mejorar sus modelos.

## 4. GitHub Models — APTO CON PEROS

```json
"github-models": {
  "api": "openai",
  "apiKey": "TU_GITHUB_PAT_MODELS_READ",
  "baseUrl": "https://models.github.ai/inference",
  "timeoutSeconds": 120
}
```

- El `apiKey` NO es una API key normal: es un Personal Access Token (fine-grained)
  de GitHub con el permiso **`models:read`** y nada más. Se crea en
  https://github.com/settings/personal-access-tokens (Gonzalo, con su cuenta gonor98).
- Modelos a usar (verificar el tier de cada uno en el Marketplace, porque el
  límite depende del tier): Low (150 req/día) para uso diario, High (50 req/día)
  solo para comparar calidad.
- Solo prototipado según sus términos; no es un backend de producción.

## 5. NVIDIA NIM — APTO CON PEROS

```json
"nvidia": {
  "api": "openai",
  "apiKey": "TU_API_KEY_NVIDIA",
  "baseUrl": "https://integrate.api.nvidia.com/v1",
  "timeoutSeconds": 180
}
```

- Modelos a usar: solo los marcados **"Free Endpoint"** en
  https://build.nvidia.com/ (ej. `nvidia/nemotron-3-nano-...`,
  `nvidia/nemotron-3.5-lightning-...`, `z-ai/glm-5.3-flash`). La lista rota y
  cada modelo tiene fecha de fin de vida: si responde 410, el modelo caducó.
- Registro: https://build.nvidia.com/ → cualquier modelo → "Generate API Key"
  (cuenta NVIDIA Developer Program + verificación de teléfono, sin tarjeta).
- Solo prototipado/evaluación según sus términos.

## 6. OpenRouter — APTO CON PEROS

```json
"openrouter": {
  "api": "openai",
  "apiKey": "TU_API_KEY_OPENROUTER",
  "baseUrl": "https://openrouter.ai/api/v1",
  "timeoutSeconds": 180
}
```

- Modelos a usar: cualquiera con sufijo `:free`, o el router automático
  `openrouter/free` (elige un modelo gratis disponible; útil porque la lista
  rota cada semana). Ejemplos de nov 2026: `google/gemma-4-31b-it:free`,
  `nvidia/nemotron-3-super-120b-a12b:free`.
- Límite: 20 RPM y **50 req/día**. Existe una compra única de USD 10 que lo sube a
  1.000 req/día; **no se hace** (regla del dueño: $0).
- Registro: https://openrouter.ai/keys (solo email, sin tarjeta para los 50/día).

## 7. Cohere — APTO CON PEROS (solo RAG, no como cerebro)

```json
"cohere": {
  "api": "openai",
  "apiKey": "TU_API_KEY_COHERE",
  "baseUrl": "https://api.cohere.com/v2/",
  "timeoutSeconds": 120
}
```

- **Advertencia:** la compatibilidad OpenAI de Cohere es parcial (su API es
  propia). Este snippet es orientativo: si OpenClaw no acepta el provider
  Cohere por esta vía, usar Cohere solo vía script/SDK para Embed/Rerank,
  no como `models.providers`.
- Uso recomendado: `embed` (2.000 inputs/min) y `rerank` (10 RPM) dentro de un
  pipeline de búsqueda; el chat (`command-a`, 20 RPM) solo para pruebas.
- Límite: **1.000 llamadas/mes en total**, y la Trial key prohíbe uso comercial
  y de producción.
- Registro: https://dashboard.cohere.com/ (la Trial key se crea sola al
  registrarse, sin tarjeta).

## 8. SambaNova Cloud — APTO CON PEROS (reserva)

```json
"sambanova": {
  "api": "openai",
  "apiKey": "TU_API_KEY_SAMBANOVA",
  "baseUrl": "https://api.sambanova.ai/v1",
  "timeoutSeconds": 120
}
```

- Modelos: `gpt-oss-120b` y `gemma-4-31B-it`. DeepSeek-V3.2 y Llama 3.3 70B salieron
  de la nube en noviembre (docs.sambanova.ai/docs/en/models/deprecations, vía el
  radar del 29-nov).
- Límite: **20 req/día por modelo**. Solo para probar, no para operar.
- Registro: https://cloud.sambanova.ai/ (sin tarjeta mientras no se vincule
  un método de pago; al vincularlo se pasa al tier Developer de pago).

## 9. Cloudflare Workers AI — APTO CON PEROS (reserva)

```json
"cloudflare": {
  "api": "openai",
  "apiKey": "TU_API_KEY_CLOUDFLARE",
  "baseUrl": "https://api.cloudflare.com/client/v4/accounts/TU_ACCOUNT_ID_CLOUDFLARE/ai/v1",
  "timeoutSeconds": 120
}
```

- `TU_ACCOUNT_ID_CLOUDFLARE` es el ID de la cuenta de Cloudflare (se ve en el
  dashboard, no es secreto, pero tampoco va en GitHub). El token es un API Token
  de Cloudflare con permiso Workers AI.
- Modelos: según el radar del 29-nov siguen gratis gpt-oss-120b, qwen3.8-27b,
  gemma-4 y `@cf/mistralai/mistral-small-3.1-24b-instruct`. El 20-nov se apagaron 24
  modelos (error 410, código 5028): verifica el ID exacto en el catálogo antes de
  usarlo.
- Límite: **10.000 neuronas/día** (~50–80 respuestas/día en el 70B).
- Registro: https://dash.cloudflare.com/ (plan Free, sin tarjeta).

## 10. Cerebras — SOLO si se verifica en consola (Mistral: DESCARTADO)

**Mistral ya no da API gratis** (corregido el 3-dic-2026; ver `planes-gratis.md`,
nota 3): su snippet se quitó. Cerebras sigue en disputa (nota 4). Si Gonzalo
verifica en la consola que el acceso gratis sigue activo sin tarjeta, el snippet es:

```json
"cerebras": {
  "api": "openai",
  "apiKey": "TU_API_KEY_CEREBRAS",
  "baseUrl": "https://api.cerebras.ai/v1",
  "timeoutSeconds": 120
}
```

- Cerebras: modelos `gpt-oss-120b`, `qwen-3.8-27b`. Registro:
  https://cloud.cerebras.ai/. Recordar: es un trial de USD 5 / 30 días, no un
  tier permanente.
- **Si la consola pide tarjeta o facturación, NO pegar el snippet: Cerebras queda
  DESCARTADO.**

## 11. Pollinations — NO incluir en OpenClaw

Sin snippet: 1 request cada 45 segundos por IP y sin SLA lo hacen inútil como
cerebro de agente. Se deja constancia del endpoint por si algún día hace falta
como último recurso manual: `https://text.pollinations.ai/openai`
(modelo Classic: `openai/gpt-oss-20b` según su APIDOCS). No necesita key.

## Bloque `agents.defaults.model` sugerido

En `openclaw.json`, dentro de `agents.defaults`, el modelo primario sigue
siendo el local. Los fallbacks en nube se ponen en orden de prioridad.
Ejemplo con los 3 primeros proveedores (pegar solo los proveedores que
Gonzalo ya haya activado con su key; un fallback a un proveedor sin key
configurada fallará):

```json
"model": {
  "primary": "ollama/qwen2.5:7b",
  "fallbacks": [
    "groq/openai/gpt-oss-120b",
    "gemini/gemini-3.5-flash-lite",
    "github-models/openai/gpt-4o-mini"
  ]
}
```

> El formato exacto de `primary`/`fallbacks` (`proveedor/modelo`) depende de
> cómo OpenClaw resuelva cada provider: en el paquete actual el local es
> `ollama/qwen2.5:7b` (provider `ollama` + modelo). Para los providers
> OpenAI-compatibles, el modelo se nombra `proveedor/<model-id>` con el
> `model-id` tal como lo publica cada proveedor (ej. `groq/openai/gpt-oss-120b`).
> Verificar con `openclaw config validate` y, si el formato difiere, ajustar
> según `docs.openclaw.ai`. No inventar IDs de modelo: los de arriba son los
> verificados en `planes-gratis.md`.

## Fallbacks sugeridos por tipo de tarea

Regla general: **Ollama local primero siempre.** La nube solo entra cuando el
7B local no llega o cuando el cupo local no es el problema (el local no tiene
cupo: el problema es velocidad y calidad). Si el ThinkPad está apagado, nada
de esto responde: el agente vive en el ThinkPad.

### Tarea rápida / corta (clasificar, resumir un correo, redactar un mensaje, responder por Telegram)

1. `ollama/qwen2.5:7b` (local, gratis siempre)
2. `groq/openai/gpt-oss-20b` (el más rápido en nube; 1.000 req/día)
3. `gemini/gemini-3.5-flash-lite` (rápido, ~500 req/día observados)
4. `openrouter/openrouter/free` (router gratis, 50 req/día)

### Tarea larga / razonamiento (auditar un repo, redactar una propuesta, comparar opciones, código complejo)

1. `ollama/qwen2.5:7b` — intentarlo primero; si la respuesta es mala o tarda demasiado, escalar
2. `gemini/gemini-3.5-flash-lite` (1M de contexto, ~500 req/día observados)
3. `groq/openai/gpt-oss-120b` (razonamiento fuerte y muy rápido; 1.000 req/día)
4. `gemini/gemini-3.8-flash` o `gemini/gemini-4-hydrogen` (los más capaces, pero **solo 20 req/día**: reservar para lo que de verdad lo necesite)
5. `nvidia/<modelo Free Endpoint>` (40 RPM; modelos grandes para una tarea puntual)

### Búsqueda / RAG (embeddings y rerank)

- Cohere Embed + Rerank vía script (no como cerebro): 1.000 llamadas/mes.
- Alternativa sin key: embeddings locales con Ollama (`nomic-embed-text`).

### Si un proveedor devuelve 429 (límite alcanzado)

- No reintentar en bucle: el agente debe pasar al siguiente fallback y avisar
  por Telegram qué proveedor se agotó ("Groq llegó a su límite diario, sigo con
  Gemini"). El límite se resetea al día siguiente (Groq, Gemini) o al mes
  (Cohere).
