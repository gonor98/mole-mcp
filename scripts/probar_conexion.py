#!/usr/bin/env python3
"""Prueba de conexión real de mole-mcp con un cliente MCP.

Arranca el servidor por stdio y por HTTP local (streamable-http en
127.0.0.1), hace initialize, lista las herramientas y llama cada herramienta
de lectura. Imprime un resumen corto por herramienta (conteos, no datos de
clientes). No escribe nada, salvo que pases --con-nota.

Uso en la laptop (PowerShell):
    $env:ESTACION_LOCAL_PATH = "C:\\Users\\jdavi\\Documents\\Estacion-IA-Nat"
    .venv\\Scripts\\python scripts\\probar_conexion.py

Uso en Linux/macOS:
    ESTACION_LOCAL_PATH=~/estacion-ia .venv/bin/python scripts/probar_conexion.py
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

try:   # mcp >= 1.2x
    from mcp.client.streamable_http import streamable_http_client as _http_client
except ImportError:   # mcp 1.12 a 1.1x
    from mcp.client.streamable_http import streamablehttp_client as _http_client

SERVER = Path(__file__).resolve().parent.parent / "server" / "mole_mcp_server.py"

READ_CALLS: list[tuple[str, dict]] = [
    ("mole_status", {}),
    ("estacion_repo_tree", {"path": ""}),
    ("estacion_read_file", {"path": "CLAUDE.md"}),
    ("estacion_pipeline_summary", {}),
    ("estacion_outreach_status", {}),
    ("estacion_search_code", {"query": "Estrublock", "max_results": 5}),
    ("estacion_leads_summary", {"top": 3}),
    ("estacion_recent_deliverables", {"days": 7}),
    ("estacion_suppression_check", {"correos": ["nadie@example.com"]}),
    ("workspace_list_files", {"pattern": "*.md"}),
]
# Llamadas que DEBEN fallar: prueban que los secretos no salen.
MUST_FAIL: list[tuple[str, dict]] = [
    ("estacion_read_file", {"path": "Cerebro-IA/.env"}),
    ("estacion_read_file", {"path": "../fuera-del-repo.txt"}),
]


def _resumen(name: str, text: str) -> str:
    """Una línea por herramienta: cifras, no contenido privado."""
    try:
        data = json.loads(text)
    except ValueError:
        first = text.strip().splitlines()[0] if text.strip() else ""
        return f"{len(text):,} caracteres; empieza: {first[:70]!r}"
    if name == "mole_status":
        return (f"modo={data.get('modo')} filtro={data.get('filtro_local')} "
                f"archivos_visibles={data.get('archivos_visibles')} "
                f"token={'sí' if data.get('github_token_configured') else 'no'}")
    if name == "estacion_repo_tree":
        return f"{len(data['entries'])} entradas en {data['path']} ({data['fuente']})"
    if name == "estacion_pipeline_summary":
        return (f"{data['total_filas']} filas; etapas {data['por_etapa']}; "
                f"con_respuesta={data['con_respuesta']} cobrados={data['cobrados']}")
    if name == "estacion_search_code":
        return f"{data['total']} coincidencias en {data.get('archivos_revisados')} archivos"
    if name == "estacion_leads_summary":
        return f"{data['total']} leads; por estado {data['por_estado']}"
    if name == "estacion_recent_deliverables":
        return f"{data['total']} entregables en {data['dias']} días ({data['metodo']})"
    if name == "estacion_suppression_check":
        return f"{len(data['resultados'])} consultado(s), {data['suprimidos']} suprimido(s)"
    if name == "workspace_list_files":
        return f"{len(data['files'])} archivos en {data['workspace_root']}"
    return f"{len(text):,} caracteres"


async def _ejercitar(session: ClientSession, con_nota: bool) -> dict:
    init = await session.initialize()
    tools = await session.list_tools()
    results = []
    calls = list(READ_CALLS)
    if con_nota:
        calls.append(("workspace_note", {"note": "prueba de conexión", "topic": "prueba"}))
    for name, args in calls:
        started = time.monotonic()
        res = await session.call_tool(name, args)
        text = res.content[0].text if res.content else ""
        ms = int((time.monotonic() - started) * 1000)
        if res.isError:
            results.append({"tool": name, "ok": False, "ms": ms, "detalle": text[:160]})
            continue
        results.append({"tool": name, "ok": True, "ms": ms, "detalle": _resumen(name, text)})
        if name == "workspace_list_files" and json.loads(text)["files"]:
            first = json.loads(text)["files"][0]
            res = await session.call_tool("workspace_read_file", {"path": first})
            body = res.content[0].text if res.content else ""
            results.append({"tool": "workspace_read_file", "ok": not res.isError, "ms": 0,
                            "detalle": body[:160] if res.isError
                            else f"{first}: {len(body):,} caracteres"})
    for name, args in MUST_FAIL:
        res = await session.call_tool(name, args)
        text = res.content[0].text if res.content else ""
        results.append({"tool": f"{name} {args['path']} (debe negarse)", "ok": bool(res.isError),
                        "ms": 0, "detalle": "negado: " + text.split(": ", 1)[-1][:90]
                        if res.isError else "¡NO se negó!"})
    return {"server": f"{init.serverInfo.name} {init.serverInfo.version}",
            "protocolo": init.protocolVersion,
            "herramientas": sorted(t.name for t in tools.tools),
            "llamadas": results}


async def por_stdio(env: dict, con_nota: bool = False) -> dict:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            return await _ejercitar(session, con_nota)


def _puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def por_http(env: dict, con_nota: bool = False, port: int | None = None) -> dict:
    port = port or _puerto_libre()
    for var in ("NO_PROXY", "no_proxy"):   # el cliente HTTP no debe ir por un proxy
        os.environ[var] = ",".join(filter(None, [os.environ.get(var), "127.0.0.1", "localhost"]))
    proc = subprocess.Popen(
        [sys.executable, str(SERVER), "--transport", "streamable-http", "--port", str(port)],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError("el servidor HTTP terminó: "
                                   + proc.stderr.read().decode("utf-8", "replace")[-400:])
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            await asyncio.sleep(0.2)
        else:
            raise RuntimeError(f"el servidor HTTP no abrió el puerto {port}")
        async with _http_client(f"http://127.0.0.1:{port}/mcp") as (read, write, _):
            async with ClientSession(read, write) as session:
                out = await _ejercitar(session, con_nota)
                out["url"] = f"http://127.0.0.1:{port}/mcp"
                return out
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        if proc.stderr:
            proc.stderr.close()


def imprimir(titulo: str, out: dict) -> None:
    print(f"\n== {titulo}: {out['server']} (protocolo {out['protocolo']})"
          + (f" en {out['url']}" if out.get("url") else ""))
    print(f"   {len(out['herramientas'])} herramientas: {', '.join(out['herramientas'])}")
    for r in out["llamadas"]:
        mark = "OK " if r["ok"] else "ERR"
        print(f"   [{mark}] {r['tool']} ({r['ms']} ms): {r['detalle']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Prueba de conexión de mole-mcp")
    parser.add_argument("--solo", choices=["stdio", "http"], help="Probar un solo transporte")
    parser.add_argument("--con-nota", action="store_true",
                        help="También prueba workspace_note (escribe una línea de prueba)")
    args = parser.parse_args()
    env = dict(os.environ)
    fallos = 0
    if args.solo in (None, "stdio"):
        out = asyncio.run(por_stdio(env, args.con_nota))
        imprimir("stdio", out)
        fallos += sum(1 for r in out["llamadas"] if not r["ok"])
    if args.solo in (None, "http"):
        out = asyncio.run(por_http(env, args.con_nota))
        imprimir("streamable-http", out)
        fallos += sum(1 for r in out["llamadas"] if not r["ok"])
    print(f"\n{'TODO OK' if not fallos else f'{fallos} llamada(s) con error (ver arriba)'}")
    return 1 if fallos else 0


if __name__ == "__main__":
    raise SystemExit(main())
