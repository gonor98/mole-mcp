# Relevo Oracle Always Free: el vigilante que nunca duerme

**Fecha:** 2 dic 2026. **Veredicto: SÍ es viable, como relevo ligero sin GPU.**
Oracle Cloud Always Free es el único servicio gratuito verificado que da una VM real
encendida 24/7 sin caducidad. No tiene GPU y no puede correr modelos, pero sí puede ser el
"relevo" del ThinkPad: el que sigue despierto cuando el ThinkPad se duerme, apaga o se va
la luz, y el que guarda la cola de tareas hasta que el ThinkPad vuelve.

**Límites verificados (fuente oficial, leída 2 dic 2026):**
https://docs.oracle.com/iaas/Content/FreeTier/resourceref.htm

## 1. Qué incluye exactamente (Always Free, para siempre, no un trial)

| Recurso | Cantidad | Nota |
|---|---|---|
| VM ARM **Ampere A1** (`VM.Standard.A1.Flex`) | **2 OCPU + 12 GB RAM en total** (1.500 OCPU-horas + 9.000 GB-horas/mes) | Una VM de 2 OCPU/12 GB, o dos de 1 OCPU/6 GB. Es el total de la cuenta, no por VM |
| VM AMD Micro (`VM.Standard.E2.1.Micro`) | **Hasta 2**, 1/8 OCPU y 1 GB c/u | Aparte de la asignación ARM; sirven para un segundo servicio diminuto |
| Disco (block volume) | **200 GB en total** (incluye los volúmenes de arranque) | El arranque mínimo es 47 GB por VM: con 2 VM ARM + 2 Micro hay que repartir bien |
| Salida de internet | **10 TB/mes** | De sobra para un gateway y un watcher |
| Región | **Solo la región "home"** (se elige al registrarse y no se puede cambiar) | Elegir una región cercana (p. ej. México/Querétaro si hay capacidad, o US East) |
| Bases de datos | 2 Autonomous AI Database (1 OCPU, 20 GB c/u), 1 MySQL HeatWave, 1 NoSQL | No hacen falta para el relevo; se listan por completitud |

**Cambio importante (jun 2026):** Oracle recortó la asignación ARM de 4 OCPU/24 GB a
2 OCPU/12 GB el 15 jun 2026, sin anuncio. Muchas guías antiguas siguen diciendo 4/24:
**no les hagas caso**. La página oficial actual dice 1.500 OCPU-horas y 9.000 GB-horas.

## 2. Requisitos y riesgos (leer antes de crear la cuenta)

1. **Pide tarjeta al registrarse** (crédito o débito, para verificación). En una cuenta
   sin upgrade a pago, Oracle dice que no puede cobrar por los recursos Always Free; el
   riesgo es crear por error un recurso de pago. **Regla: no upgrades a Pay As You Go sin
   decidirlo explícitamente, y revisa Billing → Cost Analysis tras crear la VM.**
2. **Escasez de capacidad ARM.** Las formas A1 gratuitas se agotan por región: si sale
   "out of host capacity", la propia documentación dice que pruebes otro dominio de
   disponibilidad o esperes. Las Micro AMD casi nunca tienen este problema.
3. **Reclamación por inactividad.** Oracle puede reclamar (borrar) una instancia Always
   Free si durante **7 días** el percentil 95 de CPU, red y (solo en A1) memoria están
   **todos por debajo del 20%**. Un relevo que solo espera tareas puede caer en eso.
   **Mitigación:** el relevo debe tener actividad real y medible (ver §5): sincronizar
   tareas, responder pings de salud, registrar latidos. No sirve un servidor parado.
4. **Si te pasas de la asignación** (p. ej. creas más OCPU de las permitidas), Oracle
   deshabilita las instancias A1 y las borra a los 30 días. No crear nunca más de 2 OCPU
   en total.
5. **La cuenta es de Gonzalo.** Solo él puede crearla (verificación de identidad y tarjeta).
   Mole no crea cuentas a su nombre.

## 3. Qué corre en el relevo y qué NO corre

### Sí corre (relevo ligero, CPU ARM, 2 núcleos, 12 GB)

- **Watcher / cola de tareas:** un script (Python o Node) que cada pocos minutos hace
  `git pull` de `estacion-ia` (o consulta la API de GitHub) y guarda las tareas pendientes
  en una cola local. Cuando el ThinkPad vuelve, el ThinkPad las recoge.
- **Puerta de enlace (gateway) ligera:** un pequeño servidor HTTP (p. ej. Python/Fastify)
  que recibe webhooks y los guarda; responde "recibido, en cola hasta que el ThinkPad
  despierte". **No ejecuta agentes ni modelos.**
- **Vigilante de salud (health checker):** comprueba cada 5 min si el ThinkPad responde
  por Tailscale (ping al puerto de OpenClaw) y registra cuándo se cae y cuándo vuelve.
  Puede avisar por Telegram con el bot (el bot de Telegram se sirve desde el relevo,
  que sí está siempre encendido, y solo reenvía las órdenes al ThinkPad cuando está vivo).
- **Tailscale:** el relevo se une a la misma tailnet (con la cuenta de Gonzalo) para que
  iPhone, ThinkPad y relevo se vean entre sí por la red privada.
- **Ollama con un modelo diminuto (opcional, solo si sobra RAM):** un modelo de ~1–3B en
  CPU ARM puede clasificar o resumir textos cortos. Es lento y no sustituye al ThinkPad.
  Solo si el relevo no tiene otra cosa que hacer; no es su trabajo principal.

### NO corre

- **Modelos de 7B o más con uso real.** 2 núcleos ARM no dan para inferencia útil de un
  agente; un 7B en CPU ARM es de minutos por respuesta.
- **OpenClaw o Hermes completos como agentes autónomos.** Pueden instalarse, pero sin GPU
  y con 2 núcleos, el modelo local que los alimenta sería inutilizable. El agente vive en
  el ThinkPad; el relevo solo guarda y reenvía.
- **Trabajos de GPU de ningún tipo.** No hay GPU en el tier gratuito.
- **Nada que necesite más de 12 GB de RAM o disco mayor de 200 GB.**

## 4. Pasos para crear el relevo (los hace Gonzalo en su navegador)

1. **Crear la cuenta** en oracle.com/cloud/free con su correo y su tarjeta (verificación).
   Elegir la región home (la más cercana con capacidad; si Querétaro no tiene A1, probar
   US East / Ashburn). No activar el trial de créditos de pago ni el upgrade.
2. **Crear la VM A1:** Compute → Instances → Create instance.
   - Imagen: **Ubuntu 22.04/24.04** (ARM) u Oracle Linux (la que prefiera; Ubuntu tiene más
     tutoriales).
   - Shape: **VM.Standard.A1.Flex**, **2 OCPU, 12 GB RAM**.
   - Red: asignar **IP pública** (para poder entrar por SSH) y abrir en el firewall de la
     nube (Security List) los puertos **22 (SSH)** y los que use el gateway.
   - Clave SSH: generar una nueva y **guardar la clave privada en el ThinkPad** (nunca en
     el chat ni en GitHub).
   - Boot volume: 50 GB (por defecto).
3. **Entrar por SSH** desde el ThinkPad y actualizar: `sudo apt update && sudo apt upgrade -y`.
4. **Instalar Tailscale** en la VM (misma cuenta de Gonzalo) y comprobar que el iPhone y el
   ThinkPad la ven (`tailscale status`).
5. **Instalar el watcher/cola** (script en Python o Node, a definir en la implementación;
   usa `git` para bajar las tareas de `estacion-ia` o la API de GitHub).
6. **Crear el servicio systemd** para que el watcher arranque solo al reiniciar la VM
   (ver ejemplo en §6).
7. **Comprobar la facturación:** Billing → Cost Analysis debe decir **$0.00**. Si aparece
   cualquier cobro, parar y revisar antes de seguir.
8. **Anotar en la bitácora:** región, IP pública, shape, fecha de creación y fecha del
   primer chequeo de facturación.

## 5. Cómo evitar la reclamación por inactividad (obligatorio)

Oracle reclama si CPU, red y memoria están por debajo del 20% (P95) durante 7 días. El
relevo debe generar actividad real, no tráfico falso:

- El watcher hace `git pull` / consulta de API cada 5 min (red + CPU reales).
- El health checker hace ping a los puertos del ThinkPad cada 5 min y escribe un log.
- Un **latido (heartbeat) diario**: el relevo escribe una línea en su log y (opcional)
  envía un mensaje de estado por Telegram una vez al día ("relevo vivo, ThinkPad: sí/no").
- **No** uses trucos de "minar" o de tráfico sintético para inflar el uso: el criterio es
  el percentil 95, y el objetivo es tener trabajo real, no engañar al medidor.
- Revisa una vez por semana en la consola de OCI que la instancia sigue en estado
  **Running** y que el uso no está cerca del umbral.

## 6. Ejemplo: servicio systemd del watcher (plantilla)

> Plantilla, no un archivo listo para copiar sin adaptar: las rutas y el nombre del
> script los define quien implemente el watcher. Guardar como
> `/etc/systemd/system/relevo-watcher.service` en la VM (con `sudo`).

```ini
[Unit]
Description=Relevo Oracle: watcher de tareas de estacion-ia
After=network-online.target tailscaled.service
Wants=network-online.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/relevo
ExecStart=/usr/bin/python3 /home/ubuntu/relevo/watcher.py
Restart=always
RestartSec=30
StandardOutput=append:/home/ubuntu/relevo/watcher.log
StandardError=append:/home/ubuntu/relevo/watcher.log

[Install]
WantedBy=multi-user.target
```

Comandos:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now relevo-watcher
sudo systemctl status relevo-watcher
```

## 7. Qué pasa si el relevo se cae (y qué pasa si se cae el ThinkPad)

| Situación | Qué pasa | Qué se recupera solo |
|---|---|---|
| Se cae el ThinkPad (suspensión, apagado, sin luz) | El relevo sigue vivo: guarda las tareas nuevas en cola, avisa por Telegram "ThinkPad caído, tareas en cola". Nada se pierde | Al encender el ThinkPad, el watcher local recoge la cola y sigue |
| Se cae el relevo (mantenimiento de Oracle, reclamación) | El ThinkPad sigue trabajando solo, pero nadie guarda la cola ni avisa. Las tareas nuevas que Mole deje en GitHub esperan al siguiente `git pull` del ThinkPad | Al volver el relevo, `systemd` lo rearranca y retoma la cola desde GitHub |
| Se caen los dos a la vez | Nadie atiende. Las tareas quedan guardadas en GitHub (que no se cae) y se procesan cuando vuelva el primero | Todo lo que está en GitHub sobrevive; lo que solo estaba en memoria se pierde |
| Reclamación de Oracle por inactividad | La VM se borra. Hay que crear otra y reinstalar | Solo si existe respaldo de la configuración (scripts en GitHub). **Por eso los scripts del relevo deben vivir en el repo, no solo en la VM** |

## 8. Costo real

- **$0/mes** en recursos Always Free (si no se crea nada de pago y no se hace upgrade).
- Costos que no son $0: el tiempo de Gonzalo para crear la cuenta y la VM, y la
  electricidad del ThinkPad (que sigue siendo el hub principal). El relevo no sustituye
  al ThinkPad: lo complementa.
