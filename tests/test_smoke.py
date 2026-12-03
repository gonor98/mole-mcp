"""Smoke test de punta a punta, OFFLINE: arranca mole-mcp como lo haría un
cliente real (stdio y HTTP local), contra un estacion-ia falso en una carpeta
temporal, y llama todas las herramientas. No usa red ni GITHUB_TOKEN.

Uso:
    .venv/bin/python tests/test_smoke.py          (Linux/macOS)
    .venv\\Scripts\\python tests\\test_smoke.py     (Windows)
También corre con pytest (tests/test_smoke.py::test_smoke).
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts"))

from _fixture import FAKE_SECRET, build_estacion, build_workspace  # noqa: E402
from probar_conexion import por_http, por_stdio  # noqa: E402

EXPECTED_TOOLS = {
    "mole_status", "estacion_repo_tree", "estacion_read_file",
    "estacion_pipeline_summary", "estacion_outreach_status",
    "estacion_search_code", "estacion_leads_summary",
    "estacion_recent_deliverables", "estacion_suppression_check",
    "workspace_list_files", "workspace_read_file", "workspace_note",
}


def _check(out: dict, transporte: str, notes: Path) -> list[str]:
    fallos = []
    if set(out["herramientas"]) != EXPECTED_TOOLS:
        fallos.append(f"{transporte}: herramientas distintas: {sorted(out['herramientas'])}")
    llamadas = {r["tool"]: r for r in out["llamadas"]}
    for name, r in llamadas.items():
        # CLAUDE.md no existe en el repo falso: ese error es el esperado.
        if name == "estacion_read_file":
            if r["ok"] or "versionado" not in r["detalle"]:
                fallos.append(f"{transporte}: estacion_read_file debió fallar claro: {r}")
            continue
        if not r["ok"]:
            fallos.append(f"{transporte}: {name} falló: {r['detalle']}")
        if FAKE_SECRET in r["detalle"]:
            fallos.append(f"{transporte}: {name} filtró el secreto falso")
    det = {k: v["detalle"] for k, v in llamadas.items()}
    checks = [
        ("mole_status", "modo=local"),
        ("estacion_pipeline_summary", "8 filas"),
        ("estacion_leads_summary", "4 leads"),
        ("estacion_recent_deliverables", "2 entregables en 7 días"),
        ("estacion_suppression_check", "0 suprimido"),
        ("estacion_search_code", "coincidencias"),
    ]
    for tool, needle in checks:
        if needle not in det.get(tool, ""):
            fallos.append(f"{transporte}: {tool} no dice {needle!r}: {det.get(tool)}")
    if "prueba de conexión" not in notes.read_text(encoding="utf-8"):
        fallos.append(f"{transporte}: workspace_note no escribió")
    return fallos


async def _run() -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        repo = build_estacion(base)
        ws = build_workspace(base)
        notes = base / "notas" / "mole-notes.md"
        env = dict(os.environ)
        env.pop("GITHUB_TOKEN", None)
        env.update({"ESTACION_LOCAL_PATH": str(repo), "MOLE_WORKSPACE_ROOT": str(ws),
                    "MOLE_NOTES_FILE": str(notes)})
        fallos = []
        out = await por_stdio(env, con_nota=True)
        print("stdio:", json.dumps(out["llamadas"], ensure_ascii=False)[:600], "...")
        fallos += _check(out, "stdio", notes)
        notes.unlink()
        out = await por_http(env, con_nota=True)
        print("http:", out["url"], f"{len(out['herramientas'])} herramientas")
        fallos += _check(out, "streamable-http", notes)
        return fallos


def test_smoke():
    fallos = asyncio.run(_run())
    assert not fallos, "\n".join(fallos)


if __name__ == "__main__":
    problemas = asyncio.run(_run())
    if problemas:
        print("\nFALLOS:")
        for p in problemas:
            print(" -", p)
        raise SystemExit(1)
    print("\nSMOKE TEST OK: stdio y streamable-http, 12 herramientas, sin red")
