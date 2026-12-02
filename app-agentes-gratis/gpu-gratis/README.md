# GPU y nube gratis — tabla comparativa (verificado 2 dic 2026)

**Regla de oro, antes que nada:** no existe GPU gratis siempre prendida. Lo que existe es
(1) GPU gratis **por sesiones** (Kaggle / Colab), (2) un servidor ligero **always-on sin GPU**
(Oracle Always Free, o el propio ThinkPad), y (3) pequeños servicios gratuitos que duermen
(Render, Hugging Face Spaces). Cada trabajo va al lugar que corresponde; la tabla decide.

**Cómo se verificó:** cada límite marcado "Oficial" se leyó en la página oficial del servicio
el 2 dic 2026. Los marcados "Secundaria" no se pudieron leer en la fuente oficial ese día
(página con JavaScript, 403, o cifra no publicada) y se citan como tales, con la fecha de la
fuente secundaria. Si un límite cambia, cambia la decisión: re-verifica el enlace antes de
depender de él.

## Tabla comparativa

| Servicio | Qué da gratis | Límite exacto | Sesión máx. | ¿Always-on? | ¿GPU? | Verificación |
|---|---|---|---|---|---|---|
| **Kaggle Notebooks** | Notebook Jupyter con GPU | **~30 h GPU/semana** (a veces más, según demanda); **~20 h TPU/semana**. Cuota se reinicia el sábado 00:00 UTC | **12 h** (GPU/CPU), 9 h (TPU). Sesión interactiva se detiene tras **20 min** inactiva; "Save & Run All" sigue corriendo sin navegador | No. Al terminar la sesión la máquina desaparece; solo sobrevive `/kaggle/working` (20 GB) | **Sí: 2× NVIDIA T4, 16 GB c/u** (la P100 se retiró el 15 sep 2026). TPU v5e-8 | Oficial (parcial): kaggle.com/page/GPU-tips-and-tricks dice "30 hours per week" y "up to 9 hours" por sesión — esa página está desactualizada (sigue hablando de P100). El cambio a T4 x2 y 12 h es Secundaria: fastero.com/blog/kaggle-gpu, verificado 20 nov 2026, y docs del CLI de Kaggle |
| **Google Colab (gratis)** | Notebook Jupyter con GPU | **Cuota NO publicada.** Google dice explícitamente: "Colab does not publish these limits". Guías de 2026 estiman ~15–30 h GPU/semana, pero es una estimación, no una promesa | **12 h máx.** por notebook (gratis). Se desconecta al estar inactivo (Google no publica los minutos; las guías reportan ~30–90 min) | **No, y además está prohibido intentarlo.** El FAQ prohíbe en el tier gratis: servidores web, control remoto (SSH), trabajadores distribuidos y eludir la UI del notebook. Al cerrar el navegador la ejecución se detiene y la VM se borra pronto | **Sí, cuando hay disponibilidad: T4 (16 GB)** típico, no garantizado. En horas pico puede no haber GPU | Oficial: research.google.com/colaboratory/faq.html, leído 2 dic 2026 (secciones "Resource Limits", "Which activities are restricted", "How long can notebooks run") |
| **Oracle Cloud Always Free** | VM Linux real, siempre encendida | **Ampere A1: 1.500 OCPU-horas + 9.000 GB-horas/mes = 2 OCPU + 12 GB RAM** corriendo todo el mes. **2× AMD Micro** (1/8 OCPU, 1 GB c/u). **200 GB** de disco. **10 TB** de salida/mes. Solo en la región "home" | Sin límite de sesión: es una VM, no un notebook. Corre 24/7 mientras no la reclamen | **Sí, es el único relevo always-on gratis real de esta lista.** Pero Oracle **reclama la instancia si en 7 días** el percentil 95 de CPU, red y (en A1) memoria están todos **por debajo del 20%**: hay que mantenerla con actividad real | **No. CPU ARM/x86 solamente.** Sin GPU de ningún tipo | Oficial: docs.oracle.com/iaas/Content/FreeTier/resourceref.htm, leído 2 dic 2026 |
| **Hugging Face (cuenta gratis)** | Hub de modelos + Spaces | **Inference Providers: $0 de crédito mensual** (se acabó el crédito gratis de $0,10/mes en otoño 2026). Sin crédito, las llamadas devuelven HTTP 402 hasta comprar crédito. **ZeroGPU: 5 min/día** de GPU (2 min sin iniciar sesión). **Hub API: 1.000 llamadas / 5 min.** **Spaces: solo Static gratis** para crear; Gradio/Docker nuevos exigen plan de pago; cuentas gratis en buen estado pueden alojar **2 Spaces ZeroGPU** (Gradio). CPU Basic (2 vCPU, 16 GB) no tiene costo por hora pero **duerme tras 48 h sin visitas** | ZeroGPU: 60 s de GPU por llamada por defecto | No. Los Spaces duermen; ZeroGPU es por llamada, no un servidor | **Sí, por minutos: ZeroGPU reparte una NVIDIA RTX Pro 6000 Blackwell** (media tarjeta, 48 GB, por defecto) | Secundaria: klymentiev.com/blog/huggingface-inference-api (re-verificado contra docs de HF el 27 nov 2026) y aifree.dev/learn/free-hugging-face-inference (10 nov 2026). La página oficial huggingface.co/pricing no se abrió en esta investigación |
| **Render (free)** | Web service + static sites + Postgres | **750 horas de instancia gratis por workspace y mes** (≈1 servicio corriendo todo el mes, 744 h). Web service: 0,1 CPU, 512 MB. Postgres gratis: 1 GB, **caduca a los 30 días** (+14 días de gracia, luego se borra) | El servicio **se duerme tras 15 min sin tráfico** y tarda ~1 min en despertar | **No.** Duerme a los 15 min. Un ping externo cada 14 min lo mantiene despierto, pero entonces gasta las 750 h en un solo servicio | No | Secundaria: render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026 (blog oficial de Render) y dev.to/leksitech (medido 26 nov 2026). La página render.com/pricing no se abrió en esta investigación |
| **Railway** | PaaS | **Trial: $5 de crédito, una sola vez, caduca a los 30 días.** Después: plan Free con **$1 de crédito/mes** (no acumula), 1 réplica, 0,5 GB RAM, 1 vCPU por servicio. Tarifas: $10/GB RAM/mes, $20/vCPU/mes. $1 mantiene ~100 MB de RAM todo el mes: **no alcanza para un relevo always-on** | Los servicios del plan Free duermen tras **5–10 min sin tráfico saliente** | No (con $1/mes es imposible en la práctica) | No | Secundaria: dev.to/david_viejo_4d48fdfa7cfff/railway-pricing-2026-what-it-actually-costs-23ad (ago 2026, verificado contra railway.com/pricing) y outplane.com/blog/railway-pricing (12 nov 2026) |
| **Fly.io** | MicroVMs (Machines) | **Contradictorio, no verificado.** Varias guías de oct–nov 2026 dicen: sin free tier para cuentas nuevas, solo trial de **$1 por 7 días**; la máquina más pequeña cuesta **$2,19/mes**. Una fuente del 27 nov 2026 afirma que Fly.io lanzó un plan Free el 23 nov 2026 ($5 de uso/mes con tarjeta). **No se pudo confirmar en la página oficial; no contar con Fly.io como gratis hasta verificar fly.io/pricing en el navegador** | n/a | No verificable como gratis | No (GPUs retiradas 31 jul 2026 según una guía) | Secundaria contradictoria: temps.sh/blog/fly-io-pricing-2026 y theproofdesk.com/fly-io-review (sin free tier) vs efreedirectory.com/fly-io-free-plan-limits (plan Free desde 23 nov 2026) |
| **Tailscale Personal** | Red privada (VPN mesh) iPhone ↔ ThinkPad ↔ VM Oracle | **$0, uso no comercial. Hasta 6 usuarios, dispositivos de usuario ilimitados**, 3 grupos ACL, 50 recursos etiquetados, 1.000 min/mes de recursos efímeros. Registro con Gmail personal (un dominio propio se trata como empresa y arranca trial Enterprise) | n/a (no es cómputo) | Sí: es la red que une el ThinkPad con el relevo Oracle y el iPhone | n/a | **No verificada en la página oficial: tailscale.com/pricing devolvió 403** el 2 dic 2026 (igual que el intento anterior). Secundaria convergente: ssdnodes.com/learn/tailscale-pricing-explained (1 dic 2026, leído desde la página oficial) y tech-insider.org (12 nov 2026). Re-verificar en el navegador antes de decidir |

## Regla de decisión: qué trabajo va a cada nube

| Trabajo | Dónde | Por qué |
|---|---|---|
| Fine-tuning ligero / LoRA de un modelo ≤7B, inferencia por lotes, experimentos de ML, renders 3D por lotes | **Kaggle** (primero) | Es el único con cuota semanal publicada (~30 h) y ejecución en segundo plano ("Save & Run All" sigue sin navegador). 2× T4 = 32 GB VRAM en total. Límite: nada que dure más de 12 h seguidas sin checkpoints |
| Experimento rápido, prueba de un notebook, trabajo interactivo corto con GPU | **Colab gratis** (segundo, o primero si Kaggle está en cola) | Arranque inmediato con la cuenta de Google, Drive integrado. Límite: cuota no publicada (puede negarte la GPU en horas pico), se pierde todo al cerrar el navegador, prohibido usarlo como servidor |
| Gateway / watcher / relevo always-on ligero: recibir tareas de Mole, vigilar que el ThinkPad responda, servir la PWA o un webhook, cola de trabajos | **Oracle Always Free (VM A1, 2 OCPU / 12 GB)** | Única VM gratis que no duerme ni caduca. Sin GPU: solo CPU. Ojo al riesgo de reclamación por inactividad (<20% en 7 días) y a la escasez de capacidad ARM en algunas regiones ("out of host capacity") |
| Inferencia puntual con GPU potente (p. ej. probar un modelo grande 1–2 minutos) | **Hugging Face ZeroGPU** (5 min/día) | RTX Pro 6000 con 48 GB por llamada. Solo para demos y pruebas cortas, no para un agente |
| Demo web o landing que puede dormir | **Render free** (o Vercel/Netlify, que ya usa Gonzalo) | 750 h/mes cubren un servicio, pero duerme a los 15 min. No sirve para el gateway del agente |
| Nada de esta lista | **Railway Free / Fly.io** | Railway: $1/mes no mantiene nada encendido. Fly.io: situación sin verificar; si se confirma el plan Free de $5/mes, una máquina de 256 MB ($2,19/mes) sí cabría, pero hoy no se puede afirmar |

## Lo que NO se puede hacer gratis (honesto)

1. **Un agente con GPU siempre prendido y gratis no existe.** Kaggle y Colab son sesiones con
   fecha de caducidad; Oracle no tiene GPU; HF ZeroGPU son minutos por llamada.
2. **El agente "siempre prendido" es, como mucho, un relevo ligero sin GPU** (Oracle) o el
   propio ThinkPad encendido. La GPU entra solo por sesiones programadas.
3. **Kaggle y Colab no son servidores.** No alojan un bot de Telegram, ni un gateway, ni un
   cron 24/7. Colab además lo prohíbe explícitamente en su FAQ.
4. **Todo lo gratis tiene un riesgo de cambio sin aviso.** Oracle recortó su asignación a la
   mitad el 15 jun 2026 sin anuncio; Hugging Face quitó el crédito gratis en otoño 2026;
   Fly.io cambió su free tier varias veces. Re-verifica los enlaces de "Fuentes" cada mes.

## Fuentes (todas consultadas el 2 dic 2026)

- Kaggle (oficial, desactualizada en el hardware): https://www.kaggle.com/page/GPU-tips-and-tricks
- Kaggle (secundaria, cambio T4 x2 / 12 h, verificado 20 nov 2026): https://fastero.com/blog/kaggle-gpu
- Colab FAQ (oficial): https://research.google.com/colaboratory/faq.html
- Oracle Always Free (oficial): https://docs.oracle.com/iaas/Content/FreeTier/resourceref.htm
- Hugging Face (secundaria, contra docs oficiales 27 nov 2026): https://klymentiev.com/blog/huggingface-inference-api
- Hugging Face ZeroGPU (secundaria, 10 nov 2026): https://aifree.dev/learn/free-hugging-face-inference
- Render (blog oficial + medición 26 nov 2026): https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026
- Railway (secundaria, contra railway.com/pricing 12 nov 2026): https://outplane.com/blog/railway-pricing
- Fly.io (secundaria contradictoria): https://temps.sh/blog/fly-io-pricing-2026 y https://efreedirectory.com/fly-io-free-plan-limits
- Tailscale (secundaria, leída desde la página oficial 1 dic 2026): https://www.ssdnodes.com/learn/tailscale-pricing-explained
