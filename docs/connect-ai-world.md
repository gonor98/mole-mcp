# mole y AI World (Cerebro-IA)

AI World no es solo una página: `Cerebro-IA/server.py` (puerto 8800) sirve
`mundo-ia.html` y su API, y el equipo ya tiene su propio servidor MCP,
`grupo-ia` (`Cerebro-IA/mcp_equipo.py`), por donde Claude, Hermes y OpenClaw le
mandan órdenes (`equipo_orden` → `ordenes.encolar` + `ordenes.ejecutar`).

`mole` no sustituye nada de eso. Es un complemento de **solo lectura**: datos
de estacion-ia ya resumidos (pipeline, leads, entregables, supresión) para el
agente que los necesite. Hay dos formas de usarlo desde AI World.

## 1. Un JSON con el resumen del pipeline (sin servidor)

```powershell
cd C:\Users\jdavi\Documents\mole-mcp
$env:ESTACION_LOCAL_PATH = "C:\Users\jdavi\Documents\Estacion-IA-Nat"
.venv\Scripts\python scripts\sync_pipeline_to_datos.py --out C:\Users\jdavi\Documents\mole-datos\datos-pipeline.json
```

Escribe solo conteos (sin nombres ni correos):

```json
{
  "fuente": "gonor98/estacion-ia:11-Ingresos-Gonzalo/datos/pipeline.csv (local)",
  "generado": "2026-12-03T08:07:11+00:00",
  "total_filas": 204,
  "por_etapa": {"contactado": 100, "por_contactar": 43, "perdido_o_frio": 26,
                "espera_tu_clic": 19, "respondio": 9, "cotizado": 5, "cobrado": 2},
  "con_respuesta": 34, "cobrados": 2, "esperan_tu_clic": 19
}
```

**Decisión tuya antes de escribirlo en `Cerebro-IA/publico/`:** lo que está en
`publico/` puede terminar en Vercel con `python nube/publicar_nube.py`, es
decir, público. Si los conteos del pipeline no deben ser públicos, déjalo fuera
de `publico/` y que `server.py` lo lea de otra carpeta.

## 2. mole por HTTP local (para `server.py` u otro proceso de la laptop)

```powershell
$env:ESTACION_LOCAL_PATH = "C:\Users\jdavi\Documents\Estacion-IA-Nat"
.venv\Scripts\python server\mole_mcp_server.py --transport streamable-http --port 8765
```

Escucha en `http://127.0.0.1:8765/mcp`, solo en la laptop, sin contraseña. Un
proceso local (no el navegador) habla MCP ahí: `initialize` → `tools/list` →
`tools/call`. `scripts/probar_conexion.py --solo http` es un ejemplo completo
en Python con el paquete `mcp`.

No lo abras a la red (`--host 0.0.0.0`): el servidor lo impide salvo que pases
`--permitir-red`, y aun así no tiene contraseña.

## Qué NO hace

- No da órdenes al equipo ni encola nada: eso es `grupo-ia`.
- No escribe en `Cerebro-IA/` ni en ningún archivo de estacion-ia.
- No publica a Vercel.
