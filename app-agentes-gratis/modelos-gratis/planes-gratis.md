# Planes gratis de modelos de IA — tabla comparativa

> Fecha de verificación: **2 de diciembre de 2026**.
> Método: búsqueda web + lectura de documentación oficial y de resúmenes secundarios
> que citan la documentación oficial. Cuando un dato viene de fuente secundaria se
> marca como tal. Los límites de los tiers gratis cambian sin aviso: antes de
> depender de un proveedor, confirma el límite en su consola.
>
> Regla de este proyecto: **nunca** se escriben API keys reales en ningún archivo.
> Solo placeholders tipo `TU_API_KEY_GROQ`.
>
> Leyenda de veredictos:
> - **APTO** — gratis sin tarjeta, endpoint OpenAI-compatible, sirve como backend de OpenClaw.
> - **APTO CON PEROS** — gratis, pero con un límite o condición que lo condiciona
>   (cupo muy bajo, solo evaluación/prototipado, endpoint no estándar, o datos en conflicto).
> - **DESCARTADO** — sin tier gratis real, trial con tarjeta obligatoria, o crédito único sin renovación.

## Tabla comparativa

| Proveedor | Modelos gratis (tier gratis) | Límites del tier gratis | Tarjeta | Endpoint OpenAI-compatible | Veredicto | Fuente oficial |
|---|---|---|---|---|---|---|
| **Google AI Studio (Gemini)** | Gemini 2.5 Flash, 2.5 Flash-Lite, 2.5 Pro, 3.x Flash / Flash-Lite, 4 Hydrogen (la lista rota; Pro y Carbon/Argon/Neon NO son gratis) | Flash: 15 RPM, 1.500 req/día, 1M TPM. Pro: 5 RPM, 50 req/día. Reset diario a medianoche del Pacífico. Google ya no publica una tabla fija: el límite exacto de cada proyecto se ve en AI Studio | No | **Sí** — `https://generativelanguage.googleapis.com/v1beta/openai/` (compatibilidad OpenAI documentada por Google) | **APTO** | https://ai.google.dev/gemini-api/docs/pricing — https://aistudio.google.com/apikey — https://ai.google.dev/gemini-api/docs/openai |
| **Groq** | `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b` (Llama 3.1 8B y 3.3 70B pasaron a Enterprise el 16 ago 2026, ya NO están en el free tier) | 30 RPM, 1.000 req/día, 8.000 TPM, 200.000 TPD por modelo (gpt-oss-120b/20b y qwen3.8-27b). Whisper: 20 RPM, 2.000 req/día | No | **Sí** — `https://api.groq.com/openai/v1` | **APTO** | https://console.groq.com/docs/rate-limits — https://console.groq.com/docs/models — https://groq.com/pricing |
| **OpenRouter** | Modelos con sufijo `:free` (rotan cada semana; ej. `google/gemma-4-31b-it:free`, `nvidia/nemotron-3-super:free`, `openrouter/free` como router automático) | 20 RPM. **50 req/día** si nunca se han comprado créditos; **1.000 req/día** tras una compra única de USD 10 en créditos (el cupo sube para siempre, aunque se gaste el saldo). Sin límite de tokens, solo de requests | No (para los 50/día) | **Sí** — `https://openrouter.ai/api/v1` | **APTO CON PEROS** — 50 req/día sin pagar es muy poco para un agente; con USD 10 una vez sube a 1.000/día | https://openrouter.ai/docs/use-cases/limits — https://openrouter.ai/models?max_price=0 |
| **Hugging Face Inference Providers** | Ninguno gratis: la vieja Inference API serverless gratuita fue sustituida por Inference Providers (pago por uso) | **Cuenta Free: 0 créditos de inferencia al mes.** PRO (USD 9/mes) incluye USD 2/mes. Las llamadas sin crédito fallan con HTTP 402. Solo queda gratis el Hub (1.000 req/5 min) y 5 min/día de ZeroGPU en Spaces | Sí, para comprar créditos | Sí (vía router de providers), pero irrelevante sin créditos | **DESCARTADO** — desde otoño 2026 el tier gratis de inferencia ya no existe | https://huggingface.co/docs/inference-providers/pricing — https://huggingface.co/pricing |
| **Together AI** | Ninguno gratis (algunos modelos figuran a USD 0,00 en la lista de precios, pero el acceso exige saldo) | Sin free tier. Acceso exige **compra mínima de USD 15** la primera vez (luego USD 5 por recarga). Los antiguos USD 25 de registro terminaron | Sí (compra mínima) | **Sí** — `https://api.together.xyz/v1` | **DESCARTADO** — no hay tier gratis; el crédito de USD 25 que citan guías viejas expiró | https://docs.together.ai/docs/billing — https://www.together.ai/pricing |
| **Mistral AI (La Plateforme / Mistral Studio)** | En disputa (ver nota). Antes: `mistral-small-latest`, `codestral-latest`, `open-mistral-nemo` | Antes: ~30–60 RPM, ~300K–500K TPM por modelo. Desde nov 2026 varias fuentes que releyeron la doc oficial dicen que **el plan Free ya no incluye acceso a la API** (solo presupuesto mensual para Vibe/Studio en el navegador) y que crear keys exige activar facturación. Otras fuentes (1 dic 2026) siguen listando 3 modelos gratis sin tarjeta | En disputa | **Sí** — `https://api.mistral.ai/v1` | **APTO CON PEROS** — estado confuso y contradictorio en nov–dic 2026; no usar como pilar hasta verificar en la consola | https://console.mistral.ai/ — https://docs.mistral.ai/ — https://mistral.ai/pricing |
| **Cerebras** | `gpt-oss-120b` y `qwen-3.8-27b` (según la doc de rate limits; otras fuentes listan también `gemma-4-31b` y `zai-glm-4.7`) | Tier "Free Trial": **USD 5 en créditos que caducan a los 30 días**, 5 RPM, 30K TPM sin caché, 1M tokens/hora y 1M tokens/día por modelo. Al agotarse el crédito o el plazo, el acceso se pausa hasta comprar créditos. NO es un tier permanente | En disputa: varias fuentes (nov 2026) indican que hay que añadir un método de pago verificado para activar el acceso; la doc oficial remite a la consola | **Sí** — `https://api.cerebras.ai/v1` | **APTO CON PEROS** — es un trial con caducidad, no un tier gratis permanente; si la consola pide tarjeta, queda descartado | https://cloud.cerebras.ai/ — https://inference-docs.cerebras.ai/ (rate limits) — https://cerebras.ai/pricing |
| **Cohere** | Todos los modelos con la Trial key: `command-a`, `command-r-plus`, `command-r`, `command-r7b`, Embed, Rerank | **1.000 llamadas API al mes** (compartidas entre todos los endpoints). Chat: 20 RPM. Rerank: 10 RPM. Embed: 2.000 inputs/min. La key se crea sola al registrarse | No | **Parcial** — API propia en `https://api.cohere.com/v2/` (formato Cohere, no OpenAI). Hay compatibilidad parcial documentada por terceros; en OpenClaw NO es un backend directo | **APTO CON PEROS** — sin tarjeta y útil, pero solo para evaluación/prototipado: la licencia de la Trial key **prohíbe uso comercial y de producción** | https://docs.cohere.com/docs/rate-limits — https://cohere.com/pricing — https://dashboard.cohere.com/ |
| **Fireworks AI** | Ninguno gratis de forma permanente | **USD 1 en créditos, una sola vez**, a 10 RPM. Al gastarse, la cuenta se suspende hasta añadir un método de pago y comprar créditos. Sin renovación | Sí, para seguir usando | **Sí** — `https://api.fireworks.ai/inference/v1` | **DESCARTADO** — USD 1 único no es un tier gratis | https://fireworks.ai/pricing — https://docs.fireworks.ai/ |
| **SambaNova Cloud** | `gpt-oss-120b`, `gemma-4-31b-it` (la doc lista además Llama 3.3 70B, DeepSeek V3.1/V3.2 en la tabla de límites; la lista pública varía) | Free tier (sin método de pago): **20 RPM, 20 req/día y 200.000 tokens/día por modelo**. Al vincular un pago se pasa al tier Developer (de pago) | No | **Sí** — `https://api.sambanova.ai/v1` | **APTO CON PEROS** — 20 req/día por modelo solo sirve para probar velocidad, no para operar; todos los modelos son "preview" (evaluación, no producción) | https://docs.sambanova.ai/ (rate limits) — https://sambanova.ai/pricing — https://cloud.sambanova.ai/ |
| **NVIDIA NIM (build.nvidia.com)** | Modelos marcados "Free Endpoint" (rotan; nov 2026: Nemotron 3 Ultra/Super/Lightning, GLM 5.3 Flash, MiniMax M3.1 Flash, Kimi K3.1 Pro, Mistral Large 4, Step 5 Preview, gpt-oss-20b, etc. — 38 con el filtro el 24 nov 2026) | **Hasta 40 RPM** en la mayoría de modelos, sin facturación por token. La doc oficial no publica límite diario; el payload de la propia página indica **10.000 req/día** por cuenta (fuente secundaria, 2026-10-10). El límite personal se muestra en el dashboard | No (pero exige cuenta NVIDIA Developer Program + verificación de teléfono; no disponible en algunos países) | **Sí** — `https://integrate.api.nvidia.com/v1` | **APTO CON PEROS** — gratis y generoso en RPM, pero los términos de trial lo limitan a **prototipado/evaluación, no producción**; los modelos tienen fecha de fin de vida y devuelven 410 al caducar | https://build.nvidia.com/ — https://docs.api.nvidia.com/nim/ — https://build.nvidia.com/settings/usage |
| **GitHub Models** | Catálogo multi-vendor (OpenAI GPT, Meta Llama, DeepSeek, Mistral, Phi, Cohere, xAI Grok...). El catálogo rota | Por tier de modelo (cuenta Copilot Free): **Low: 15 RPM, 150 req/día** (8.000 tokens in / 4.000 out por req). **High: 10 RPM, 50 req/día**. Razonamiento: 1–2 RPM, 8–15 req/día. Embeddings: 15 RPM, 150 req/día | No | **Sí** — `https://models.github.ai/inference` (chat: `/inference/chat/completions`) | **APTO CON PEROS** — gratis y sin tarjeta, pero cupos diarios muy bajos y **solo para prototipado/experimentación** según sus términos; Gonzalo ya tiene cuenta de GitHub (gonor98), así que es el más fácil de activar | https://docs.github.com/en/github-models/use-github-models/prototyping-with-ai-models — https://github.com/marketplace/models — https://models.github.ai/ |
| **Cloudflare Workers AI** *(extra, no estaba en la lista)* | Llama 3.3 70B, Llama 3.1 8B, Mistral, Gemma, Qwen, DeepSeek, etc. (algunos modelos nuevos exigen plan de pago) | **10.000 neuronas/día gratis** (unidad de cómputo de Cloudflare), reset 00:00 UTC. Equivale a ~130K tokens de salida/día en Llama 3.1 8B o ~50–80 respuestas/día en Llama 3.3 70B. Texto: 300 RPM | No | **Sí** — `https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1` (OpenAI-compatible) | **APTO CON PEROS** — gratis real sin tarjeta, pero el cupo en neuronas es pequeño para un agente que habla mucho y exige cuenta de Cloudflare con `account_id`; útil como refuerzo puntual | https://developers.cloudflare.com/workers-ai/platform/pricing/ — https://developers.cloudflare.com/workers-ai/ |
| **Chutes** *(extra, no estaba en la lista)* | Ninguno gratis | Sin free tier desde el **15 de marzo de 2026** (antes: 200 req/día Early Access). Pago por uso, sin mínimo publicado; planes Plus USD 10/mes y Pro USD 20/mes | Sí | **Sí** — `https://api.chutes.ai/v1` (antes `https://llm.chutes.ai`) | **DESCARTADO** — la propia página de precios dice "We do not offer a free tier at this time" | https://chutes.ai/pricing — https://chutes.ai/ |
| **Pollinations** *(extra, no estaba en la lista)* | Texto (Classic API): modelo único publicado `GPT-OSS 20B`. La plataforma con key (enter.pollinations.ai) ofrece más modelos, pero ya no es el tier sin cuenta | **Sin cuenta ni key: 1 request cada 45 segundos por IP** (texto e imágenes), sin SLA y con caché de resultados (la misma URL devuelve la misma respuesta). Con registro gratuito (Seed tier): 1 cada 5 s. Al superar el límite responde 402 con `Retry-After` | No | **Sí** — `https://text.pollinations.ai/openai` (`/v1/chat/completions`) | **APTO CON PEROS** — el único 100% sin cuenta ni key, pero 1 req/45 s lo hace inútil como cerebro de agente; solo sirve como último recurso o para generar imágenes (Flux gratis) | https://pollinations.ai/ — https://raw.githubusercontent.com/pollinations/pollinations/master/APIDOCS.md — https://enter.pollinations.ai/ |

## Resumen de veredictos

- **Verificados: 15** (12 de la lista pedida + 3 extras: Cloudflare Workers AI, Chutes, Pollinations).
- **APTOS: 2** — Google AI Studio (Gemini) y Groq.
- **APTOS CON PEROS: 9** — OpenRouter, Mistral, Cerebras, Cohere, SambaNova, NVIDIA NIM, GitHub Models, Cloudflare Workers AI, Pollinations.
- **DESCARTADOS: 4** — Hugging Face Inference Providers, Together AI, Fireworks AI, Chutes.

## Notas y conflictos detectados (leer antes de usar)

1. **Google ya no publica tabla fija de límites.** La doc oficial de rate limits remite a
   AI Studio ("los límites se ven en tu proyecto"). Los valores de Flash (15 RPM /
   1.500 RPD) y Pro (5 RPM / 50 RPD) son los que reportan varias fuentes secundarias
   de oct–nov 2026 citando la doc oficial. Verificar en AI Studio tras crear la key.
   Además: en el free tier Google puede usar los prompts para mejorar sus modelos, y
   Google recortó los límites sin aviso en dic 2025. No es un pilar 100% estable.
2. **Groq retiró Llama del free tier.** Llama 3.1 8B y 3.3 70B pasaron a Enterprise el
   16 ago 2026. Los modelos gratis actuales son `openai/gpt-oss-120b`,
   `openai/gpt-oss-20b` y `qwen/qwen3.8-27b`. Cualquier tutorial que cite Llama en Groq
   gratis está desactualizado.
3. **Mistral: fuentes en conflicto.** Una fuente que releyó la doc oficial el 18 nov 2026
   afirma que el plan Free ya no incluye acceso a la API (cambio entre el 1 y el 5 nov
   2026) y que crear keys exige activar facturación; otras fuentes del 1 dic 2026
   siguen listando 3 modelos gratis sin tarjeta. No se pudo abrir la página oficial de
   precios en esta verificación. **Acción: Gonzalo debe comprobarlo en
   https://console.mistral.ai/ al registrarse; si pide facturación, Mistral pasa a
   DESCARTADO.**
4. **Cerebras: trial, no tier.** La doc oficial llama al nivel gratuito "Free Trial":
   USD 5 que caducan a los 30 días. Varias fuentes de nov 2026 indican que hay que
   añadir un método de pago verificado para activar el acceso; otras dicen que no.
   **Acción: si la consola pide tarjeta, Cerebras pasa a DESCARTADO.**
5. **Together AI y Hugging Face: guías viejas mienten.** Muchas comparativas aún
   prometen USD 25 de Together y "1.000 req/día gratis" de Hugging Face. Ambos
   terminaron en 2026: Together exige USD 15 de compra mínima; HF Free tiene
   0 créditos de inferencia. No gastar tiempo en ellos.
6. **Cohere, NVIDIA, GitHub Models y SambaNova: solo evaluación.** Sus términos
   limitan el tier gratis a prototipado/evaluación, no a producción ni (Cohere) a uso
   comercial. Para un agente personal de Gonzalo es un uso razonable, pero no se puede
   vender como servicio sobre ellos.
7. **OpenRouter: el truco de los USD 10.** Sin pagar, 50 req/día. Una sola compra de
   USD 10 en créditos sube el cupo a 1.000 req/día para siempre (aunque se gaste el
   saldo). Es la única "compra" que este proyecto recomienda valorar, porque no es
   una suscripción: es un pago único que multiplica por 20 el tier gratis.
8. **Los modelos `:free` de OpenRouter y los "Free Endpoint" de NVIDIA rotan.**
   Nunca fijar un solo modelo en la config: usar el router `openrouter/free` o
   listar 2–3 modelos por proveedor en los fallbacks.

## Fuentes (todas consultadas el 2 dic 2026)

- Google: https://ai.google.dev/gemini-api/docs/pricing · https://aistudio.google.com/apikey · https://ai.google.dev/gemini-api/docs/openai
- Groq: https://console.groq.com/docs/rate-limits · https://console.groq.com/docs/models
- OpenRouter: https://openrouter.ai/docs/use-cases/limits · https://openrouter.ai/models?max_price=0
- Hugging Face: https://huggingface.co/docs/inference-providers/pricing · https://huggingface.co/pricing
- Together AI: https://docs.together.ai/docs/billing · https://www.together.ai/pricing
- Mistral: https://console.mistral.ai/ · https://docs.mistral.ai/ · https://mistral.ai/pricing
- Cerebras: https://cloud.cerebras.ai/ · https://inference-docs.cerebras.ai/
- Cohere: https://docs.cohere.com/docs/rate-limits · https://cohere.com/pricing
- Fireworks: https://fireworks.ai/pricing · https://docs.fireworks.ai/
- SambaNova: https://docs.sambanova.ai/ · https://cloud.sambanova.ai/
- NVIDIA: https://build.nvidia.com/ · https://docs.api.nvidia.com/nim/
- GitHub Models: https://docs.github.com/en/github-models/use-github-models/prototyping-with-ai-models · https://github.com/marketplace/models
- Cloudflare: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Chutes: https://chutes.ai/pricing
- Pollinations: https://pollinations.ai/ · https://raw.githubusercontent.com/pollinations/pollinations/master/APIDOCS.md
- Fuentes secundarias que citan la doc oficial (nov 2026): devgems.io (Groq), teamday.ai y
  dev.to/lightningdev123 (OpenRouter), aionx.co y klymentiev.com (Hugging Face),
  aionx.co / efreedirectory.com / grabaicredits.com (Together), enrai.web.id y aifree.dev
  (Mistral), apidog.com y stacksfree.com (Cerebras), benchleader.com (resumen multi-proveedor
  del 28 nov 2026), troiana.net (SambaNova), byoklist.com y agentdeals.dev (NVIDIA),
  toolchew.com (GitHub Models), dev.to (Cloudflare), gengrades.com y arcanumrpgs.com (Chutes).
