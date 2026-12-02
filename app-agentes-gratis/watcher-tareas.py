#!/usr/bin/env python3
"""watcher-tareas.py — Vigilante local de tareas para OpenClaw.

Vigila una bandeja local (por defecto ~/.openclaw/workspace/inbox) y cada
tarea nueva en formato .md la inyecta al gateway de OpenClaw por su webhook
local POST /hooks/agent. Despues mueve el archivo a procesadas/ (o a
fallidas/ si algo salio mal) y escribe watcher.log.

Requisitos:
  - OpenClaw corriendo en esta misma maquina con hooks habilitados:
    en openclaw.json: {"hooks": {"enabled": true, "token": "SECRETO", "path": "/hooks"}}
  - El token del hook en la variable de entorno OPENCLAW_HOOK_TOKEN.
    Nunca escribas el token en este script ni en el repo.
  - Python 3 estandar, sin librerias externas.

Uso:
  python watcher-tareas.py [--once] [--interval 60] [--inbox RUTA]
    --once      revisa la bandeja una vez y sale
    --interval  segundos entre revisiones (por defecto 60)
    --inbox     ruta de la bandeja (por defecto ~/.openclaw/workspace/inbox)

El gateway de OpenClaw escucha solo en loopback (127.0.0.1:18789) por
defecto: este script solo funciona en la misma maquina. Eso es intencional.
"""

import argparse
import json
import logging
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

DEFAULT_HOOK_URL = "http://127.0.0.1:18789/hooks/agent"


def setup_logging(script_dir: Path) -> logging.Logger:
    log_file = script_dir / "watcher.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("watcher-tareas")


def send_to_openclaw(hook_url: str, token: str, message: str, log: logging.Logger) -> bool:
    """Inyecta un turno al agente. Devuelve True si el gateway lo acepto (202)."""
    payload = json.dumps({"message": message, "agentId": "main"}).encode("utf-8")
    req = urllib.request.Request(
        hook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            log.info("Gateway respondio %s", resp.status)
            return resp.status in (200, 202)
    except urllib.error.HTTPError as e:
        log.error("Gateway devolvio HTTP %s: %s", e.code, e.read().decode("utf-8", "replace")[:500])
        return False
    except Exception as e:  # noqa: BLE001 - el vigilante no debe morir por un fallo de red
        log.error("No se pudo contactar el gateway (%s): %s", hook_url, e)
        return False


def process_inbox(inbox: Path, hook_url: str, token: str, log: logging.Logger) -> None:
    done_dir = inbox / "procesadas"
    fail_dir = inbox / "fallidas"
    done_dir.mkdir(parents=True, exist_ok=True)
    fail_dir.mkdir(parents=True, exist_ok=True)

    for task_file in sorted(inbox.glob("*.md")):
        text = task_file.read_text(encoding="utf-8").strip()
        if not text:
            log.warning("Archivo vacio, se ignora: %s", task_file.name)
            continue
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        if send_to_openclaw(hook_url, token, text, log):
            dest = done_dir / f"{stamp}-{task_file.name}"
            task_file.rename(dest)
            log.info("Tarea entregada a OpenClaw: %s -> %s", task_file.name, dest.name)
        else:
            dest = fail_dir / f"{stamp}-{task_file.name}"
            task_file.rename(dest)
            log.error("Tarea NO entregada, movida a fallidas: %s", dest.name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Vigilante de tareas para OpenClaw (local).")
    parser.add_argument("--once", action="store_true", help="Revisa una vez y sale.")
    parser.add_argument("--interval", type=int, default=60, help="Segundos entre revisiones (def. 60).")
    parser.add_argument("--inbox", type=str, default="", help="Ruta de la bandeja de tareas.")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    log = setup_logging(script_dir)

    token = os.environ.get("OPENCLAW_HOOK_TOKEN", "").strip()
    if not token:
        log.error("Falta la variable de entorno OPENCLAW_HOOK_TOKEN. "
                  "Pon el token secreto del hook ahi, nunca en el script.")
        return 2
    hook_url = os.environ.get("OPENCLAW_HOOK_URL", DEFAULT_HOOK_URL).strip()

    inbox = Path(args.inbox) if args.inbox else Path.home() / ".openclaw" / "workspace" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    log.info("Vigilando %s -> %s", inbox, hook_url)

    if args.once:
        process_inbox(inbox, hook_url, token, log)
        return 0

    while True:
        try:
            process_inbox(inbox, hook_url, token, log)
        except Exception as e:  # noqa: BLE001 - el vigilante sigue aunque falle una pasada
            log.error("Error en la pasada: %s", e)
        time.sleep(max(10, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
