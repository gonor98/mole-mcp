#!/usr/bin/env python3
"""Escribe un JSON chico con el resumen del pipeline (solo conteos, sin nombres
ni correos) para un panel como AI World.

Usa el mismo código que el servidor MCP: modo local si ESTACION_LOCAL_PATH
apunta al clon de estacion-ia (sin token), si no, GitHub con GITHUB_TOKEN.

Uso (PowerShell):
    $env:ESTACION_LOCAL_PATH = "C:\\Users\\jdavi\\Documents\\Estacion-IA-Nat"
    python scripts\\sync_pipeline_to_datos.py --out C:\\ruta\\datos-pipeline.json

OJO: lo que se ponga en Cerebro-IA/publico/ puede terminar en Vercel (público).
Decide tú si los conteos del pipeline pueden ser públicos antes de escribir ahí.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))

import mole_mcp_server as mole  # noqa: E402


def build_payload() -> dict:
    s = mole.pipeline_summary()
    return {
        "fuente": f"{s['repo']}:{s['pipeline_path']} ({s['fuente'].split(' (')[0]})",
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "total_filas": s["total_filas"],
        "por_etapa": s["por_etapa"],
        "por_estado": s["por_estado"],
        "por_canal": s["por_canal"],
        "con_respuesta": s["con_respuesta"],
        "cobrados": s["cobrados"],
        "esperan_tu_clic": s["esperan_tu_clic"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Resumen de pipeline.csv a JSON para un panel")
    parser.add_argument("--out", required=True, help="Ruta del JSON de salida")
    args = parser.parse_args()
    try:
        payload = build_payload()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK: {payload['total_filas']} filas -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
