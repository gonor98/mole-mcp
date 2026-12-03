# Modelos gratis para los agentes — índice

> Proyecto "agentes autónomos gratis" de Gonzalo Acuña Nava.
> Fecha de verificación: **2 de diciembre de 2026**. Corregido el **3 de diciembre**
> con el radar del equipo (`Cerebro-IA/RADAR-IA-2026-11-29.md` y `Cerebro-IA/radar/hallazgos-2026-11-29.json` (estacion-ia)): ver `planes-gratis.md`.
> Idea de diseño: **Ollama local primero** (siempre gratis, sin API), nube
> gratis como refuerzo para lo que el 7B local no aguanta. El agente cambia de
> modelo según la tarea.

## Archivos de esta carpeta

| Archivo | Qué es | Para quién |
|---|---|---|
| `planes-gratis.md` | Tabla comparativa completa de 15 proveedores: modelos gratis, límites exactos, tarjeta sí/no, endpoint OpenAI-compatible sí/no, veredicto (APTO / APTO CON PEROS / DESCARTADO) y fuente oficial con fecha | Coordinador y Gonzalo (decidir qué activar) |
| `proveedores-openclaw.md` | Snippets JSON listos para pegar en `models.providers` de `openclaw.json` (solo APTOS y APTOS CON PEROS), con placeholders, baseUrl verificados, orden de prioridad y fallbacks por tipo de tarea | Coordinador (integrar en la config) y Gonzalo (pegar sus keys en el ThinkPad) |
| `conexiones.md` | (a) Qué se conecta SIN credenciales: búsquedas web, RSS/Atom, GitHub público, APIs públicas sin key. (b) Qué exige cuenta/key que SOLO Gonzalo puede crear, con link de registro, dónde va cada valor y qué deja de funcionar si no la crea | Coordinador y Gonzalo |
| `README.md` | Este índice | Todos |

## Resultado en una línea

- **15 proveedores verificados** (12 pedidos + 3 extras: Cloudflare, Chutes, Pollinations).
- **2 APTOS:** Groq y Google Gemini.
- **8 APTOS CON PEROS:** OpenRouter, Cerebras, Cohere, SambaNova, NVIDIA NIM, GitHub Models, Cloudflare Workers AI, Pollinations.
- **5 DESCARTADOS:** Hugging Face, Together AI, Fireworks AI, Chutes y Mistral (sin API gratis desde nov 2026).

## Los 3 mejores recomendados

1. **Groq** — `gpt-oss-120b`: 30 RPM, 1.000 req/día, **8.000 tokens/min** y 200.000 tokens/día. El más rápido; una llamada de más de ~8K tokens falla.
2. **Google Gemini** — `gemini-3.5-flash-lite`: 10 RPM, **~500 req/día** (observado), contexto de 1M tokens. `gemini-2.5-flash` se redirige solo a este modelo desde el 1-dic-2026; para lo difícil, `gemini-3.8-flash` o `gemini-4-hydrogen` (20 req/día).
3. **GitHub Models** — tier Low: 15 RPM, 150 req/día. Sin tarjeta y Gonzalo ya tiene cuenta (gonor98); acceso a GPT, Llama y DeepSeek para comparar.

## Cómo usar estos archivos

1. Leer `planes-gratis.md` y elegir qué proveedores activar.
2. Gonzalo crea las keys (ver `conexiones.md`, parte B; mínimo: Telegram + Groq + Gemini).
3. El coordinador pega los snippets de `proveedores-openclaw.md` en el
   `openclaw.json` del paquete `openclaw-agente/`, con los placeholders
   `TU_...` intactos (las keys reales solo viven en el ThinkPad).
4. En el ThinkPad: sustituir los placeholders, correr
   `openclaw config validate && openclaw doctor`, y probar cada proveedor con
   una pregunta corta.
5. Re-verificar los límites en cada consola antes de depender de un proveedor:
   los tiers gratis cambian sin aviso (en 2026 ya cayeron el free tier de
   Hugging Face, el crédito de Together, el free tier de Chutes y los modelos
   Llama de Groq).

## Advertencias

- **Nunca** escribir API keys reales en estos archivos ni subirlas a GitHub.
  Solo placeholders `TU_...`.
- **Mistral ya no da API gratis: DESCARTADO** (nota 3 de `planes-gratis.md`).
  **Cerebras sigue en disputa** (nota 4): verificar en su consola; si pide
  tarjeta, queda descartado.
- Los tiers gratis de Cohere, NVIDIA, GitHub Models y SambaNova son solo para
  **prototipado/evaluación** según sus términos (Cohere además prohíbe uso
  comercial con la Trial key).
- Google ya no publica tabla fija de límites de Gemini: el límite exacto de
  cada proyecto se consulta en AI Studio.
