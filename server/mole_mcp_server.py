#!/usr/bin/env python3
"""mole-mcp — servidor MCP de SOLO LECTURA para la Estación IA (estacion-ia).

Herramientas estacion_* (dos modos):
- Modo local (el recomendado en la laptop): si ESTACION_LOCAL_PATH apunta a un
  clon local de estacion-ia, lee del disco. Solo sirve archivos versionados en
  Git (los mismos que se ven en GitHub), nunca .env, llaves, memoria, logs ni
  correos con destinatarios, aunque estén en la carpeta. No necesita token.
- Modo GitHub (respaldo): si no hay ESTACION_LOCAL_PATH, lee gonor98/estacion-ia
  por la API de GitHub con GITHUB_TOKEN (fine-grained, Contents: Read).

Herramientas workspace_*: listar y leer archivos de texto bajo
MOLE_WORKSPACE_ROOT, y workspace_note, la ÚNICA escritura: añade una línea al
archivo de notas MOLE_NOTES_FILE (que no puede estar dentro de estacion-ia).

Nada de este servidor envía, publica ni escribe en estacion-ia. El token solo
se lee de la variable de entorno y nunca se imprime, ni en errores.

Uso (stdio, por defecto):
    python server/mole_mcp_server.py

Uso (HTTP local, para el panel AI World u otros clientes):
    python server/mole_mcp_server.py --transport streamable-http --port 8765
"""

from __future__ import annotations

import argparse
import base64
import csv
import fnmatch
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations

__version__ = "0.2.0"

DEFAULT_OWNER = "gonor98"
DEFAULT_REPO = "estacion-ia"
DEFAULT_REF = "main"
DEFAULT_PIPELINE = "11-Ingresos-Gonzalo/datos/pipeline.csv"
DEFAULT_LEADS = "03-Agencia-Web-y-Diseno/datos/leads.csv"
DEFAULT_SUPRESION = "11-Ingresos-Gonzalo/datos/supresion.csv"
GITHUB_API = "https://api.github.com"

MAX_FILE_CHARS = 200_000         # texto máximo devuelto por lectura
MAX_READ_BYTES = 2_000_000       # bytes máximos leídos del disco por archivo
MAX_HTTP_BYTES = 8_000_000       # bytes máximos leídos de una respuesta HTTP
MAX_LIST = 500                   # entradas máximas por listado
MAX_WALK = 50_000                # archivos máximos recorridos al listar
MAX_SEARCH_FILE_BYTES = 1_000_000
SEARCH_TIME_BUDGET = 15.0        # segundos
HTTP_TIMEOUT = 30
GIT_TIMEOUT = 20
TRACKED_TTL = 60.0               # segundos que se recuerda la lista de Git
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")

INSTRUCTIONS = (
    "mole-mcp: lectura de la Estación IA (repo estacion-ia) y notas locales. "
    "Todo es de solo lectura salvo workspace_note, que solo añade una línea al "
    "archivo de notas. Este servidor no envía correos ni mensajes, no publica y "
    "no escribe en estacion-ia: cualquier envío lo hace Gonzalo o Nat con su "
    "clic. Empieza con mole_status para ver el modo (local o GitHub)."
)

mcp = FastMCP("mole-mcp", instructions=INSTRUCTIONS, log_level="WARNING")
if hasattr(mcp, "_mcp_server"):   # que initialize diga la versión de mole-mcp, no la del SDK
    mcp._mcp_server.version = __version__

_READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                             idempotentHint=True, openWorldHint=False)
_READ_ONLY_REPO = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                                  idempotentHint=True, openWorldHint=True)
_APPEND_NOTE = ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                               idempotentHint=False, openWorldHint=False)


# ---------------------------------------------------------------------------
# Archivos que nunca se sirven
# ---------------------------------------------------------------------------

# Nombres (de archivo o carpeta) bloqueados siempre, en cualquier modo,
# aunque estén versionados por error. Se comparan en minúsculas.
_SECRET_NAME_PATTERNS = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.kdbx",
    "id_rsa*", "id_ed25519*", "*secret*", "*credential*", "accesos*",
    ".netrc", ".npmrc", ".pypirc", "auth.json", "*.sqlite", "*.sqlite3", "*.db",
)
_SECRET_NAME_ALLOW = {".env.example"}
# Carpetas bloqueadas siempre.
_DENY_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".vercel"}
# Carpetas bloqueadas cuando no hay Git para saber qué está versionado.
# Reflejan el .gitignore de estacion-ia: memoria y logs de agentes, borradores
# de correo con destinatarios, el clon (cara/voz), lotes de prospección, etc.
_FALLBACK_DENY_DIRS = {
    "memoria", "memoria-compartida", "logs", "correo", "estudios", "perfiles",
    "clon", "prospeccion", "_repos", "_repos-escaneo", "13-estudio-video",
    "work", "dist", "build", ".claude",
}
_BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tif", ".tiff",
    ".mp4", ".mov", ".webm", ".mkv", ".avi", ".mp3", ".wav", ".m4a", ".ogg",
    ".pdf", ".zip", ".gz", ".tgz", ".7z", ".rar", ".exe", ".dll", ".so",
    ".dylib", ".woff", ".woff2", ".ttf", ".otf", ".psd", ".ai", ".docx",
    ".xlsx", ".pptx", ".bin", ".pkl", ".pyc", ".sqlite", ".db", ".glb",
}


def _denied(rel: str, fallback: bool) -> bool:
    """True si la ruta relativa (con '/') toca algo que nunca se sirve."""
    for seg in rel.split("/"):
        s = seg.lower()
        if not s:
            continue
        if s in _DENY_DIRS or (fallback and s in _FALLBACK_DENY_DIRS):
            return True
        if s in _SECRET_NAME_ALLOW:
            continue
        if any(fnmatch.fnmatchcase(s, pat) for pat in _SECRET_NAME_PATTERNS):
            return True
    return False


def _blocked_error(rel: str) -> RuntimeError:
    return RuntimeError(
        f"'{rel}' está bloqueado por seguridad (secretos, .env, memoria, logs, "
        "correos con destinatarios o carpetas internas). Este servidor nunca "
        "lo sirve."
    )


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

def _clean_rel(path: str | None) -> str:
    """Normaliza una ruta relativa al repo: '/' como separador, sin '.', sin
    '..', sin unidad de Windows. Lanza RuntimeError si intenta salir."""
    raw = path or ""
    if "\x00" in raw:
        raise RuntimeError("Ruta inválida.")
    p = raw.replace("\\", "/").strip()
    if re.match(r"^[A-Za-z]:", p) or p.startswith("//"):
        raise RuntimeError(f"Usa rutas relativas al repo, no absolutas: {raw!r}")
    parts = []
    for seg in p.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            raise RuntimeError(f"Ruta fuera de la raíz permitida: {raw!r}")
        parts.append(seg)
    return "/".join(parts)


def _confined(root: Path, rel: str) -> Path:
    """Ruta absoluta dentro de root, siguiendo enlaces. Si un enlace o un '..'
    la saca de root, lanza RuntimeError."""
    target = (root / rel).resolve() if rel else root
    if target != root and not target.is_relative_to(root):
        raise RuntimeError(f"Ruta fuera de la raíz permitida (enlace o ..): {rel!r}")
    return target


def _ci(s: str) -> str:
    """Comparación de rutas: sin distinguir mayúsculas en Windows."""
    return s.lower() if os.name == "nt" else s


def _read_text_file(target: Path, label: str) -> str:
    """Lee un archivo de texto con tope de bytes. Rechaza binarios."""
    if target.suffix.lower() in _BINARY_EXT:
        raise RuntimeError(f"'{label}' es un archivo binario; solo se leen archivos de texto.")
    size = target.stat().st_size
    with target.open("rb") as fh:
        raw = fh.read(MAX_READ_BYTES + 1)
    if b"\x00" in raw[:8192]:
        raise RuntimeError(f"'{label}' parece binario; solo se leen archivos de texto.")
    text = raw[:MAX_READ_BYTES].decode("utf-8", "replace")
    if len(raw) > MAX_READ_BYTES:
        text += f"\n\n[... truncado: el archivo pesa {size:,} bytes ...]"
    return text.lstrip("﻿")


def _cap_chars(text: str) -> str:
    if len(text) > MAX_FILE_CHARS:
        return (text[:MAX_FILE_CHARS]
                + f"\n\n[... truncado: archivo de {len(text):,} caracteres ...]")
    return text


# ---------------------------------------------------------------------------
# Modo local (ESTACION_LOCAL_PATH)
# ---------------------------------------------------------------------------

def _env_path(name: str) -> str:
    return os.environ.get(name, "").strip().strip('"').strip("'")


def _local_root() -> Path | None:
    """Raíz del clon local, o None si ESTACION_LOCAL_PATH no está puesto."""
    raw = _env_path("ESTACION_LOCAL_PATH")
    if not raw:
        return None
    try:
        root = Path(raw).expanduser().resolve(strict=True)
    except (OSError, RuntimeError):
        raise RuntimeError(
            f"ESTACION_LOCAL_PATH apunta a una carpeta que no existe: {raw!r}. "
            "Corrige la ruta o quita la variable para usar GitHub."
        ) from None
    if not root.is_dir():
        raise RuntimeError(f"ESTACION_LOCAL_PATH no es una carpeta: {raw!r}")
    return root


def _local_root_or_none() -> Path | None:
    try:
        return _local_root()
    except RuntimeError:
        return None


def _git(root: Path, *args: str) -> bytes:
    """Corre git en modo lectura. Nunca hereda la entrada estándar (que en
    stdio es el canal MCP) ni escribe en la salida estándar."""
    git = shutil.which("git")
    if not git:
        raise RuntimeError("git no está instalado o no está en el PATH")
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"      # no tomar candados: solo leemos
    env["GIT_TERMINAL_PROMPT"] = "0"
    proc = subprocess.run(
        [git, "-C", str(root), "-c", "core.fsmonitor=false",
         "-c", "core.quotepath=false", *args],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=GIT_TIMEOUT,
        env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(err[0][:200] if err else f"git salió con {proc.returncode}")
    return proc.stdout


_TRACKED_CACHE: dict[str, tuple[float, dict[str, str] | None, str]] = {}


def _tracked(root: Path) -> tuple[dict[str, str] | None, str]:
    """Archivos versionados en Git, como {clave_comparación: ruta_real}.
    None si no hay Git: entonces se usa la lista de bloqueo de respaldo."""
    key = str(root)
    now = time.monotonic()
    hit = _TRACKED_CACHE.get(key)
    if hit and now - hit[0] < TRACKED_TTL:
        return hit[1], hit[2]
    try:
        out = _git(root, "ls-files", "-z")
        files = {_ci(p): p for p in out.decode("utf-8", "replace").split("\0") if p}
        result = (files, "git: solo archivos versionados")
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        result = (None, f"lista de bloqueo (sin git: {exc})")
    _TRACKED_CACHE[key] = (now, result[0], result[1])
    return result


def _local_list(root: Path, rel: str) -> list[dict]:
    tracked, _ = _tracked(root)
    fallback = tracked is None
    if rel and _denied(rel, fallback):
        raise _blocked_error(rel)
    target = _confined(root, rel)
    entries: list[dict] = []
    if tracked is not None:
        if rel and _ci(rel) in tracked:
            real = tracked[_ci(rel)]
            size = target.stat().st_size if target.is_file() else None
            return [{"name": real.rsplit("/", 1)[-1], "type": "file", "size": size, "path": real}]
        prefix = _ci(rel + "/") if rel else ""
        plen = len(rel) + 1 if rel else 0
        children: dict[str, str] = {}
        for low, real in tracked.items():
            if not low.startswith(prefix):
                continue
            name, sep, _ = real[plen:].partition("/")
            children.setdefault(name, "dir" if sep else "file")
        if rel and not children:
            raise RuntimeError(f"No existe o no está versionado en Git: {rel!r}")
        for name, kind in sorted(children.items(), key=lambda kv: (kv[1] != "dir", kv[0].lower())):
            child_rel = f"{rel}/{name}" if rel else name
            if _denied(child_rel, False):
                continue
            size = None
            if kind == "file":
                try:
                    size = (root / child_rel).stat().st_size
                except OSError:
                    size = None   # versionado pero borrado en la copia de trabajo
            entries.append({"name": name, "type": kind, "size": size, "path": child_rel})
            if len(entries) >= MAX_LIST:
                break
        return entries
    # Sin Git: listado del disco con la lista de bloqueo de respaldo.
    if not target.exists():
        raise RuntimeError(f"No existe: {rel!r}")
    if target.is_file():
        return [{"name": target.name, "type": "file", "size": target.stat().st_size, "path": rel}]
    for entry in sorted(os.scandir(target), key=lambda e: (not e.is_dir(), e.name.lower())):
        child_rel = f"{rel}/{entry.name}" if rel else entry.name
        if _denied(child_rel, True):
            continue
        try:
            resolved = Path(entry.path).resolve()
        except OSError:
            continue
        if resolved != root and not resolved.is_relative_to(root):
            continue   # enlace que sale de la raíz
        is_dir = resolved.is_dir()
        entries.append({"name": entry.name, "type": "dir" if is_dir else "file",
                        "size": None if is_dir else resolved.stat().st_size,
                        "path": child_rel})
        if len(entries) >= MAX_LIST:
            break
    return entries


def _local_read(root: Path, rel: str) -> str:
    if not rel:
        raise RuntimeError("Falta la ruta del archivo.")
    tracked, _ = _tracked(root)
    fallback = tracked is None
    if _denied(rel, fallback):
        raise _blocked_error(rel)
    if tracked is not None:
        if _ci(rel) not in tracked:
            raise RuntimeError(
                f"'{rel}' no está versionado en Git o no existe. En modo local "
                "solo se leen archivos versionados (lo mismo que se ve en GitHub)."
            )
        rel = tracked[_ci(rel)]
    target = _confined(root, rel)
    if not target.is_file():
        raise RuntimeError(f"No existe el archivo (o es una carpeta): {rel!r}")
    return _read_text_file(target, rel)


def _local_files_under(root: Path, prefix: str) -> list[str]:
    """Archivos visibles bajo prefix (versionados o, sin Git, del disco)."""
    tracked, _ = _tracked(root)
    out: list[str] = []
    if tracked is not None:
        p = _ci(prefix + "/") if prefix else ""
        for low, real in tracked.items():
            if low.startswith(p) and not _denied(real, False):
                out.append(real)
        return sorted(out)
    base = _confined(root, prefix)
    for dirpath, dirnames, filenames in os.walk(base):
        rel_dir = Path(dirpath).relative_to(root).as_posix()
        rel_dir = "" if rel_dir == "." else rel_dir
        dirnames[:] = [d for d in dirnames
                       if not _denied(f"{rel_dir}/{d}" if rel_dir else d, True)
                       and not os.path.islink(os.path.join(dirpath, d))]
        for name in filenames:
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if not _denied(rel, True) and not os.path.islink(os.path.join(dirpath, name)):
                out.append(rel)
            if len(out) >= MAX_WALK:
                return sorted(out)
    return sorted(out)


# ---------------------------------------------------------------------------
# Modo GitHub
# ---------------------------------------------------------------------------

_OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
_REPO_RE = re.compile(r"^[A-Za-z0-9._-]{1,100}$")
_REF_RE = re.compile(r"^[A-Za-z0-9._/-]{1,200}$")


def _token() -> str:
    return os.environ.get("GITHUB_TOKEN", "").strip()


def _scrub(text: str) -> str:
    """Quita el token de cualquier texto antes de devolverlo (defensa extra)."""
    tok = _token()
    return text.replace(tok, "***") if tok else text


def _allowed_repos() -> set[str]:
    raw = os.environ.get("MOLE_ALLOWED_REPOS", "").strip()
    items = raw.split(",") if raw else [f"{DEFAULT_OWNER}/{DEFAULT_REPO}"]
    return {i.strip().lower() for i in items if i.strip()}


def _check_repo(owner: str, repo: str, ref: str) -> None:
    if not _OWNER_RE.match(owner or "") or not _REPO_RE.match(repo or "") \
            or repo in (".", ".."):
        raise RuntimeError(f"owner/repo inválido: {owner!r}/{repo!r}")
    if f"{owner}/{repo}".lower() not in _allowed_repos():
        raise RuntimeError(
            f"El repo {owner}/{repo} no está permitido. Este servidor solo lee: "
            f"{', '.join(sorted(_allowed_repos()))} (se amplía con MOLE_ALLOWED_REPOS)."
        )
    if not _REF_RE.match(ref or "") or ".." in ref:
        raise RuntimeError(f"ref inválido: {ref!r}")


def _gh_request(url: str, accept: str = "application/vnd.github+json") -> bytes:
    """GET a api.github.com con tope de tamaño. Errores claros y sin token."""
    headers = {"Accept": accept, "User-Agent": f"mole-mcp/{__version__}",
               "X-GitHub-Api-Version": "2022-11-28"}
    if _token():
        headers["Authorization"] = f"Bearer {_token()}"
    req = urllib.request.Request(url, headers=headers)
    shown = url.split("?", 1)[0]
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            data = resp.read(MAX_HTTP_BYTES + 1)
    except urllib.error.HTTPError as exc:
        body = _scrub(exc.read(2000).decode("utf-8", "replace"))[:300]
        remaining = exc.headers.get("X-RateLimit-Remaining") if exc.headers else None
        if exc.code == 429 or (exc.code == 403 and (remaining == "0" or "rate limit" in body.lower())):
            raise RuntimeError(
                "GitHub devolvió límite de peticiones (rate limit). Sin token el "
                "límite es 60/hora por IP; con GITHUB_TOKEN sube a 5.000/hora. "
                "En la laptop usa mejor ESTACION_LOCAL_PATH (no gasta cuota). "
                "Detalle: " + body) from None
        if exc.code == 404:
            raise RuntimeError(
                "GitHub devolvió 404. Si el repo es privado (estacion-ia lo es), "
                "configura GITHUB_TOKEN (fine-grained, Contents: Read, solo ese "
                "repo) o usa ESTACION_LOCAL_PATH. También puede que la ruta no "
                f"exista: {shown}. Detalle: " + body) from None
        if exc.code in (401, 403):
            raise RuntimeError(
                "GitHub rechazó la autenticación (401/403). Revisa GITHUB_TOKEN: "
                "fine-grained PAT con Contents: Read sobre gonor98/estacion-ia, "
                "sin caducar. Detalle: " + body) from None
        raise RuntimeError(f"GitHub API {exc.code} en {shown}: {body}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"No se pudo contactar api.github.com: {exc.reason}") from None
    except TimeoutError:
        raise RuntimeError("GitHub no respondió a tiempo (30 s).") from None
    if len(data) > MAX_HTTP_BYTES:
        raise RuntimeError("La respuesta de GitHub pasa de 8 MB; pide un archivo o carpeta más chico.")
    return data


def _gh_json(url: str):
    return json.loads(_gh_request(url).decode("utf-8", "replace"))


def _gh_contents_url(owner: str, repo: str, rel: str, ref: str) -> str:
    quoted = "/".join(urllib.parse.quote(seg, safe="") for seg in rel.split("/")) if rel else ""
    return (f"{GITHUB_API}/repos/{owner}/{repo}/contents/{quoted}"
            f"?ref={urllib.parse.quote(ref, safe='')}")


def _gh_file_text(owner: str, repo: str, rel: str, ref: str) -> str:
    if Path(rel).suffix.lower() in _BINARY_EXT:
        raise RuntimeError(f"'{rel}' es un archivo binario; solo se leen archivos de texto.")
    url = _gh_contents_url(owner, repo, rel, ref)
    data = _gh_json(url)
    if isinstance(data, list) or data.get("type") == "dir":
        raise RuntimeError(f"'{rel}' es una carpeta; usa estacion_repo_tree.")
    if data.get("type") not in (None, "file"):
        raise RuntimeError(f"'{rel}' no es un archivo normal ({data.get('type')}).")
    if data.get("encoding") == "base64" and data.get("content"):
        raw = base64.b64decode(data["content"])
    else:
        # Archivos de 1 a 100 MB: la API no trae el contenido; se pide en crudo.
        raw = _gh_request(url, accept="application/vnd.github.raw")
    if b"\x00" in raw[:8192]:
        raise RuntimeError(f"'{rel}' parece binario; solo se leen archivos de texto.")
    return raw.decode("utf-8", "replace").lstrip("﻿")


# ---------------------------------------------------------------------------
# Lectura unificada (local o GitHub)
# ---------------------------------------------------------------------------

def _local_for(owner: str, repo: str) -> Path | None:
    """Raíz local si aplica (solo para el repo por defecto)."""
    root = _local_root()
    if root is not None and owner.lower() == DEFAULT_OWNER and repo.lower() == DEFAULT_REPO:
        return root
    return None


def _fuente(root: Path | None, owner: str, repo: str, ref: str) -> str:
    if root is not None:
        return "local (copia de trabajo en ESTACION_LOCAL_PATH)"
    return f"github {owner}/{repo}@{ref}"


def _repo_text(path: str, ref: str, owner: str, repo: str) -> tuple[str, str]:
    """(texto completo, fuente). Sin truncar a MAX_FILE_CHARS (para CSV)."""
    rel = _clean_rel(path)
    root = _local_for(owner, repo)
    if root is not None:
        return _local_read(root, rel), _fuente(root, owner, repo, ref)
    _check_repo(owner, repo, ref)
    if not rel:
        raise RuntimeError("Falta la ruta del archivo.")
    if _denied(rel, False):
        raise _blocked_error(rel)
    return _gh_file_text(owner, repo, rel, ref), _fuente(None, owner, repo, ref)


def _csv_rows(text: str, label: str, required: tuple[str, ...]) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    if reader.fieldnames is None:
        raise RuntimeError(f"'{label}' no tiene encabezado CSV.")
    fields = [f.strip() for f in reader.fieldnames]
    missing = [c for c in required if c not in fields]
    if missing:
        raise RuntimeError(
            f"'{label}' no tiene las columnas {missing}. Columnas encontradas: {fields}")
    rows = []
    for row in reader:
        clean = {(k or "").strip(): (v or "").strip() if isinstance(v, str) else v
                 for k, v in row.items()}
        if any(isinstance(v, str) and v for v in clean.values()):
            rows.append(clean)
    return rows


def _count(values) -> dict:
    counts: dict[str, int] = {}
    for v in values:
        key = (v or "").strip() or "(vacío)"
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


# Etapas del pipeline según los estados reales de pipeline.csv (dic 2026).
_ETAPAS = (
    ("cobrado", {"cobrado", "ganado", "cerrado", "pagado"}),
    ("respondio", {"respondido", "respondio", "respondió"}),
    ("espera_tu_clic", {"borrador", "por enviar (captcha)", "pausa (pide cuenta)"}),
    ("contactado", {"enviado", "enviada", "contactado", "en proceso"}),
    ("por_contactar", {"identificado"}),
    ("perdido_o_frio", {"perdido", "rebotado", "fria", "fría", "descartado"}),
)


def _etapa(estado: str) -> str:
    e = (estado or "").strip().lower()
    if e.startswith("cotizado"):
        return "cotizado"
    for etapa, estados in _ETAPAS:
        if e in estados:
            return etapa
    return "otro" if e else "(vacío)"


def pipeline_summary(ref: str = DEFAULT_REF, pipeline_path: str = DEFAULT_PIPELINE,
                     owner: str = DEFAULT_OWNER, repo: str = DEFAULT_REPO) -> dict:
    """Resumen de pipeline.csv. Lo usan las herramientas MCP y el script de
    sincronización del panel."""
    text, fuente = _repo_text(pipeline_path, ref, owner, repo)
    rows = _csv_rows(text, pipeline_path, ("estado", "canal"))
    por_etapa = _count(_etapa(r.get("estado", "")) for r in rows)
    return {
        "repo": f"{owner}/{repo}",
        "fuente": fuente,
        "pipeline_path": pipeline_path,
        "total_filas": len(rows),
        "por_etapa": por_etapa,
        "por_estado": _count(r.get("estado") for r in rows),
        "por_canal": _count(r.get("canal") for r in rows),
        "con_respuesta": sum(1 for r in rows if r.get("respuesta")),
        "cobrados": por_etapa.get("cobrado", 0),
        "esperan_tu_clic": por_etapa.get("espera_tu_clic", 0),
    }


def _dump(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Herramientas MCP — estado
# ---------------------------------------------------------------------------

@mcp.tool(annotations=_READ_ONLY)
def mole_status() -> str:
    """Estado del servidor: versión, modo (local o GitHub), filtro de archivos,
    si hay token (solo sí/no, nunca el valor), repos permitidos, workspace y
    archivo de notas."""
    info: dict = {"server": "mole-mcp", "version": __version__,
                  "default_repo": f"{DEFAULT_OWNER}/{DEFAULT_REPO}",
                  "default_ref": DEFAULT_REF, "default_pipeline": DEFAULT_PIPELINE}
    try:
        root = _local_root()
        local_error = None
    except RuntimeError as exc:
        root, local_error = None, str(exc)
    if root is not None:
        tracked, filtro = _tracked(root)
        info.update({
            "modo": "local",
            "estacion_local_path": str(root),
            "filtro_local": filtro,
            "archivos_visibles": len(tracked) if tracked is not None else None,
            "pipeline_encontrado": (root / DEFAULT_PIPELINE).is_file(),
            "leads_encontrado": (root / DEFAULT_LEADS).is_file(),
        })
    else:
        info["modo"] = "github"
        if local_error:
            info["error_local"] = local_error
    info["github_token_configured"] = bool(_token())
    info["repos_permitidos_github"] = sorted(_allowed_repos())
    ws = _workspace_root()
    info["workspace_root"] = str(ws)
    info["workspace_existe"] = ws.is_dir()
    info["notes_file"] = str(_notes_file())
    return _dump(info)


# ---------------------------------------------------------------------------
# Herramientas MCP — repo estacion-ia
# ---------------------------------------------------------------------------

@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_repo_tree(path: str = "", ref: str = DEFAULT_REF,
                       owner: str = DEFAULT_OWNER, repo: str = DEFAULT_REPO) -> str:
    """Lista archivos y carpetas de un directorio de estacion-ia (por defecto
    la raíz). En modo local lee la copia en disco (solo lo versionado; `ref` se
    ignora); en modo GitHub, la rama `ref`. Devuelve nombre, tipo, tamaño y ruta."""
    rel = _clean_rel(path)
    root = _local_for(owner, repo)
    if root is not None:
        entries = _local_list(root, rel)
    else:
        _check_repo(owner, repo, ref)
        if rel and _denied(rel, False):
            raise _blocked_error(rel)
        data = _gh_json(_gh_contents_url(owner, repo, rel, ref))
        if isinstance(data, dict):
            data = [data]
        entries = [
            {"name": it.get("name"), "type": it.get("type"),
             "size": it.get("size"), "path": it.get("path")}
            for it in data if not _denied(it.get("path") or "", False)
        ][:MAX_LIST]
    return _dump({"owner": owner, "repo": repo,
                  "ref": "copia local" if root is not None else ref,
                  "fuente": _fuente(root, owner, repo, ref),
                  "path": rel or "/", "entries": entries,
                  "truncado": len(entries) >= MAX_LIST})


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_read_file(path: str, ref: str = DEFAULT_REF,
                       owner: str = DEFAULT_OWNER, repo: str = DEFAULT_REPO) -> str:
    """Lee un archivo de texto de estacion-ia (ruta relativa al repo, p. ej.
    '11-Ingresos-Gonzalo/CLAUDE.md'). En modo local lee la copia en disco y
    `ref` se ignora. Más de 200.000 caracteres se truncan. Nunca sirve .env,
    llaves, memoria, logs ni archivos sin versionar."""
    text, _ = _repo_text(path, ref, owner, repo)
    return _cap_chars(text)


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_pipeline_summary(ref: str = DEFAULT_REF,
                              pipeline_path: str = DEFAULT_PIPELINE,
                              owner: str = DEFAULT_OWNER,
                              repo: str = DEFAULT_REPO) -> str:
    """Resumen de pipeline.csv: total de filas, conteos por etapa, por estado
    y por canal, cuántas tienen respuesta, cuántas están cobradas y cuántas
    esperan tu clic (borrador, captcha o cuenta). Columnas reales: fecha,
    canal, empresa, contacto, email, puesto_o_servicio, pais, pago_estimado,
    estado, fecha_contacto, respuesta, siguiente_paso, fuente, notas."""
    return _dump(pipeline_summary(ref, pipeline_path, owner, repo))


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_outreach_status(ref: str = DEFAULT_REF) -> str:
    """Resumen ejecutivo del outreach en texto plano (lo mismo que
    estacion_pipeline_summary, en frases cortas)."""
    s = pipeline_summary(ref)

    def fmt(d: dict) -> str:
        return ", ".join(f"{k} {v}" for k, v in d.items())

    return "\n".join([
        f"Pipeline estacion-ia ({DEFAULT_PIPELINE}, {s['fuente']}): "
        f"{s['total_filas']} oportunidades.",
        f"Por etapa: {fmt(s['por_etapa'])}.",
        f"Por estado: {fmt(s['por_estado'])}.",
        f"Por canal: {fmt(s['por_canal'])}.",
        f"Con respuesta registrada: {s['con_respuesta']}. Cobrados: {s['cobrados']}. "
        f"Esperan tu clic (borrador, captcha o cuenta): {s['esperan_tu_clic']}.",
    ])


_QUALIFIER_RE = re.compile(r"\b(repo|org|user|owner)\s*:\s*\S+", re.I)


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_search_code(query: str, path_prefix: str = "", max_results: int = 50,
                         owner: str = DEFAULT_OWNER, repo: str = DEFAULT_REPO) -> str:
    """Busca texto en estacion-ia. En modo local busca en los archivos de texto
    versionados (sin distinguir mayúsculas; opcionalmente solo bajo
    `path_prefix`) y es confiable. En modo GitHub usa la búsqueda de código de
    GitHub, que ha devuelto 0 resultados con incomplete_results=true para este
    repo: ahí un vacío NO prueba que el texto no exista."""
    q = (query or "").strip()
    if len(q) < 2:
        raise RuntimeError("La búsqueda necesita al menos 2 caracteres.")
    if len(q) > 200:
        raise RuntimeError("La búsqueda es demasiado larga (máximo 200 caracteres).")
    max_results = max(1, min(int(max_results), 200))
    prefix = _clean_rel(path_prefix)
    if prefix and _denied(prefix, False):
        raise _blocked_error(prefix)
    root = _local_for(owner, repo)
    if root is not None:
        needle = q.lower()
        items: list[dict] = []
        scanned = 0
        started = time.monotonic()
        timed_out = False
        for rel in _local_files_under(root, prefix):
            if Path(rel).suffix.lower() in _BINARY_EXT:
                continue
            if time.monotonic() - started > SEARCH_TIME_BUDGET:
                timed_out = True
                break
            try:
                target = _confined(root, rel)
                if not target.is_file() or target.stat().st_size > MAX_SEARCH_FILE_BYTES:
                    continue
                raw = target.read_bytes()
            except (OSError, RuntimeError):
                continue
            if b"\x00" in raw[:8192]:
                continue
            scanned += 1
            text = raw.decode("utf-8", "replace")
            if needle not in text.lower():
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if needle in line.lower():
                    items.append({"path": rel, "line": n, "snippet": line.strip()[:200]})
                    if len(items) >= max_results:
                        break
            if len(items) >= max_results:
                break
        return _dump({"query": q, "fuente": _fuente(root, owner, repo, ""),
                      "path_prefix": prefix or "/", "archivos_revisados": scanned,
                      "total": len(items),
                      "truncado": len(items) >= max_results or timed_out,
                      "items": items})
    _check_repo(owner, repo, DEFAULT_REF)
    clean_q = _QUALIFIER_RE.sub("", q).strip()
    if not clean_q:
        raise RuntimeError("La búsqueda quedó vacía al quitar calificadores repo:/org:/user:.")
    scope = f" path:{prefix}" if prefix else ""
    url = (f"{GITHUB_API}/search/code?per_page={min(max_results, 100)}&q="
           f"{urllib.parse.quote(clean_q + scope + f' repo:{owner}/{repo}')}")
    data = _gh_json(url)
    items = [{"path": it.get("path"), "url": it.get("html_url")}
             for it in data.get("items", []) if not _denied(it.get("path") or "", False)]
    return _dump({"query": clean_q, "fuente": _fuente(None, owner, repo, DEFAULT_REF),
                  "total_count": data.get("total_count"),
                  "incomplete_results": data.get("incomplete_results"),
                  "aviso": "Búsqueda de GitHub: un resultado vacío no prueba ausencia.",
                  "items": items[:max_results]})


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_leads_summary(top: int = 10, leads_path: str = DEFAULT_LEADS,
                           ref: str = DEFAULT_REF) -> str:
    """Resumen de los leads de la agencia web (03-Agencia-Web-y-Diseno/datos/
    leads.csv): total, conteo por estado y por municipio, puntaje, último
    contacto, y los `top` leads en 'borrador' (esperan tu revisión) ordenados
    por puntaje. Columnas reales: negocio, ciudad, url, problema, puntaje,
    estado, ultimo_contacto. Solo lee: no contacta a nadie."""
    top = max(0, min(int(top), 50))
    text, fuente = _repo_text(leads_path, ref, DEFAULT_OWNER, DEFAULT_REPO)
    rows = _csv_rows(text, leads_path, ("negocio", "estado"))

    def puntaje(r: dict) -> float | None:
        try:
            return float((r.get("puntaje") or "").replace(",", "."))
        except ValueError:
            return None

    scores = [p for p in (puntaje(r) for r in rows) if p is not None]
    fechas = sorted(r["ultimo_contacto"] for r in rows if r.get("ultimo_contacto"))
    borradores = sorted((r for r in rows if r.get("estado", "").lower() == "borrador"),
                        key=lambda r: -(puntaje(r) or 0))
    return _dump({
        "fuente": fuente,
        "leads_path": leads_path,
        "total": len(rows),
        "por_estado": _count(r.get("estado") for r in rows),
        "por_municipio": _count((r.get("ciudad") or "").split(" (")[0] for r in rows),
        "puntaje": ({"min": min(scores), "max": max(scores),
                     "promedio": round(sum(scores) / len(scores), 2)} if scores else None),
        "ultimo_contacto_mas_reciente": fechas[-1] if fechas else None,
        "con_ultimo_contacto": len(fechas),
        "borradores_por_puntaje": [
            {"negocio": r.get("negocio"), "ciudad": r.get("ciudad"),
             "puntaje": r.get("puntaje"), "problema": (r.get("problema") or "")[:160],
             "url": r.get("url") or None}
            for r in borradores[:top]
        ],
    })


def _is_deliverable(rel: str, area: str) -> bool:
    if area and not _ci(rel).startswith(_ci(area + "/")):
        return False
    return "entregables" in rel.split("/")[:-1]


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_recent_deliverables(days: int = 7, area: str = "", limit: int = 100,
                                 ref: str = DEFAULT_REF) -> str:
    """Entregables (archivos dentro de cualquier carpeta 'entregables/') que se
    agregaron o cambiaron en los últimos `days` días, del más nuevo al más
    viejo, con fecha y mensaje del commit. `area` limita a una carpeta (p. ej.
    '03-Agencia-Web-y-Diseno' o 'Cerebro-IA/empresas/ndg-studio'). En modo
    local usa el historial de Git de la copia (o la fecha del archivo si no hay
    Git); en modo GitHub revisa hasta 30 commits."""
    days = max(1, min(int(days), 90))
    limit = max(1, min(int(limit), 300))
    area = _clean_rel(area)
    if re.search(r"[*?\[\]:]", area):
        raise RuntimeError("`area` debe ser una carpeta, sin comodines.")
    if area and _denied(area, False):
        raise _blocked_error(area)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    since_iso = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    found: dict[str, dict] = {}
    root = _local_for(DEFAULT_OWNER, DEFAULT_REPO)
    metodo = ""
    if root is not None:
        tracked, _ = _tracked(root)
        if tracked is not None:
            metodo = "historial de git (copia local)"
            spec = f":(glob){area}/**/entregables/**" if area else ":(glob)**/entregables/**"
            out = _git(root, "log", f"--since={since_iso}", "--diff-filter=AMR",
                       "--name-only", "--format=%x1e%h%x1f%cI%x1f%s", "--", spec)
            for chunk in out.decode("utf-8", "replace").split("\x1e"):
                lines = [ln for ln in chunk.splitlines() if ln.strip()]
                if not lines or "\x1f" not in lines[0]:
                    continue
                sha, fecha, asunto = (lines[0].split("\x1f", 2) + ["", ""])[:3]
                for rel in lines[1:]:
                    rel = rel.strip().strip('"')
                    if rel in found or not _is_deliverable(rel, area) or _denied(rel, False):
                        continue
                    found[rel] = {"path": rel, "fecha": fecha, "commit": sha,
                                  "mensaje": asunto[:140], "existe": _ci(rel) in tracked}
        else:
            metodo = "fecha de modificación de los archivos (sin git)"
            for rel in _local_files_under(root, area):
                if not _is_deliverable(rel, area):
                    continue
                try:
                    mtime = datetime.fromtimestamp((root / rel).stat().st_mtime, timezone.utc)
                except OSError:
                    continue
                if mtime >= since:
                    found[rel] = {"path": rel, "fecha": mtime.isoformat(timespec="seconds"),
                                  "commit": None, "mensaje": None, "existe": True}
        truncado_commits = False
        fuente = _fuente(root, DEFAULT_OWNER, DEFAULT_REPO, ref)
    else:
        _check_repo(DEFAULT_OWNER, DEFAULT_REPO, ref)
        metodo = "API de commits de GitHub"
        base = f"{GITHUB_API}/repos/{DEFAULT_OWNER}/{DEFAULT_REPO}"
        commits = _gh_json(f"{base}/commits?sha={urllib.parse.quote(ref, safe='')}"
                           f"&since={since_iso}&per_page=100")
        truncado_commits = len(commits) > 30
        for c in commits[:30]:
            sha = c.get("sha", "")
            if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
                continue
            detail = _gh_json(f"{base}/commits/{sha}")
            fecha = ((detail.get("commit") or {}).get("committer") or {}).get("date", "")
            asunto = ((detail.get("commit") or {}).get("message") or "").splitlines()[:1]
            for f in detail.get("files", []):
                rel = f.get("filename") or ""
                if f.get("status") not in ("added", "modified", "renamed", "changed"):
                    continue
                if rel in found or not _is_deliverable(rel, area) or _denied(rel, False):
                    continue
                found[rel] = {"path": rel, "fecha": fecha, "commit": sha[:7],
                              "mensaje": (asunto[0] if asunto else "")[:140], "existe": True}
        fuente = _fuente(None, DEFAULT_OWNER, DEFAULT_REPO, ref)
    items = sorted(found.values(), key=lambda d: d["fecha"] or "", reverse=True)
    return _dump({"fuente": fuente, "metodo": metodo, "desde": since_iso, "dias": days,
                  "area": area or "(todas)", "total": len(items),
                  "truncado": len(items) > limit or truncado_commits,
                  "entregables": items[:limit]})


_EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}$")


@mcp.tool(annotations=_READ_ONLY_REPO)
def estacion_suppression_check(correos: list[str], ref: str = DEFAULT_REF) -> str:
    """Revisa si uno o varios correos están en la lista de no contactar
    (11-Ingresos-Gonzalo/datos/supresion.csv: rebotes y bajas) antes de
    preparar un borrador. Devuelve solo lo consultado (máximo 100 correos)."""
    if not correos:
        raise RuntimeError("Pasa al menos un correo.")
    if len(correos) > 100:
        raise RuntimeError("Máximo 100 correos por consulta.")
    text, fuente = _repo_text(DEFAULT_SUPRESION, ref, DEFAULT_OWNER, DEFAULT_REPO)
    rows = _csv_rows(text, DEFAULT_SUPRESION, ("correo",))
    index: dict[str, dict] = {}
    for r in rows:
        key = (r.get("correo") or "").lower()
        if key:
            index.setdefault(key, r)
    out = []
    for raw in correos:
        email = (raw or "").strip().lower()
        if not _EMAIL_RE.match(email):
            out.append({"correo": raw, "valido": False, "suprimido": None})
            continue
        hit = index.get(email)
        out.append({"correo": email, "valido": True, "suprimido": bool(hit),
                    "motivo": hit.get("motivo") if hit else None,
                    "fecha": hit.get("fecha") if hit else None})
    return _dump({"fuente": fuente, "lista": DEFAULT_SUPRESION,
                  "suprimidos": sum(1 for o in out if o.get("suprimido")),
                  "resultados": out})


# ---------------------------------------------------------------------------
# Herramientas MCP — workspace local
# ---------------------------------------------------------------------------

def _workspace_root() -> Path:
    raw = _env_path("MOLE_WORKSPACE_ROOT") or "~/workspace/goals"
    return Path(raw).expanduser().resolve()


def _notes_file() -> Path:
    raw = _env_path("MOLE_NOTES_FILE")
    return Path(raw).expanduser() if raw else Path.home() / "workspace" / "mole-notes.md"


_PATTERN_RE = re.compile(r"^[\w\-. *?\[\]]{1,64}$")


@mcp.tool(annotations=_READ_ONLY)
def workspace_list_files(subdir: str = "", pattern: str = "*.md") -> str:
    """Lista archivos del workspace local (MOLE_WORKSPACE_ROOT, por defecto
    ~/workspace/goals) cuyo NOMBRE coincide con el patrón (p. ej. '*.md',
    '*.csv', '*'). Busca en subcarpetas. No sale de la raíz ni sigue enlaces
    que salgan de ella. Máximo 500 resultados."""
    root = _workspace_root()
    if not root.is_dir():
        raise RuntimeError(f"No existe el workspace: {root}. Revisa MOLE_WORKSPACE_ROOT.")
    if (not pattern or "/" in pattern or "\\" in pattern or ".." in pattern
            or not _PATTERN_RE.match(pattern)):
        raise RuntimeError("Patrón inválido: usa solo un patrón de nombre, p. ej. '*.md'.")
    rel = _clean_rel(subdir)
    if rel and _denied(rel, False):
        raise _blocked_error(rel)
    base = _confined(root, rel)
    if not base.is_dir():
        raise RuntimeError(f"No existe el directorio: {rel or '.'}")
    files: list[str] = []
    visited = 0
    truncated = False
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames
                             if not os.path.islink(os.path.join(dirpath, d))
                             and d.lower() not in _DENY_DIRS)
        for name in sorted(filenames):
            visited += 1
            if not fnmatch.fnmatch(name, pattern):
                continue
            full = Path(dirpath) / name
            try:
                resolved = full.resolve()
            except OSError:
                continue
            if not resolved.is_relative_to(root) or not resolved.is_file():
                continue   # enlace que sale de la raíz
            rel_file = full.relative_to(root).as_posix()
            if _denied(rel_file, False):
                continue
            files.append(rel_file)
            if len(files) >= MAX_LIST:
                truncated = True
                break
        if truncated or visited >= MAX_WALK:
            truncated = True
            break
    return _dump({"workspace_root": str(root), "subdir": rel or ".", "pattern": pattern,
                  "files": sorted(files), "truncado": truncated})


@mcp.tool(annotations=_READ_ONLY)
def workspace_read_file(path: str) -> str:
    """Lee un archivo de texto del workspace local (bajo MOLE_WORKSPACE_ROOT).
    No permite salir de esa raíz (ni con '..' ni con enlaces) y nunca lee
    .env ni llaves. Máximo 200.000 caracteres."""
    root = _workspace_root()
    rel = _clean_rel(path)
    if not rel:
        raise RuntimeError("Falta la ruta del archivo.")
    if _denied(rel, False):
        raise _blocked_error(rel)
    target = _confined(root, rel)
    if not target.is_file():
        raise RuntimeError(f"No existe el archivo: {rel!r}")
    return _cap_chars(_read_text_file(target, rel))


@mcp.tool(annotations=_APPEND_NOTE)
def workspace_note(note: str, topic: str = "general") -> str:
    """Añade UNA línea con fecha y hora al archivo de notas (MOLE_NOTES_FILE,
    por defecto ~/workspace/mole-notes.md). Es la única escritura del
    servidor: no modifica otro archivo, no envía nada y no puede escribir
    dentro de estacion-ia."""
    clean = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", note or "")
    clean = " / ".join(ln.strip() for ln in clean.splitlines() if ln.strip())
    if not clean:
        raise RuntimeError("La nota está vacía.")
    if len(clean) > 4000:
        raise RuntimeError("La nota es demasiado larga (máximo 4.000 caracteres).")
    tema = re.sub(r"[^\w\- ]", "", topic or "", flags=re.UNICODE).strip()[:40] or "general"
    notes_file = _notes_file()
    if notes_file.is_symlink():
        raise RuntimeError("MOLE_NOTES_FILE es un enlace simbólico; usa un archivo normal.")
    resolved = notes_file.resolve()
    estacion = _local_root_or_none()
    if estacion is not None and (resolved == estacion or resolved.is_relative_to(estacion)):
        raise RuntimeError(
            "MOLE_NOTES_FILE está dentro de ESTACION_LOCAL_PATH; estacion-ia es de "
            "solo lectura para este servidor. Pon el archivo de notas fuera del repo.")
    if resolved.exists() and not resolved.is_file():
        raise RuntimeError("MOLE_NOTES_FILE no es un archivo.")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with resolved.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"- {stamp} [{tema}] {clean}\n")
    return f"Nota registrada en {resolved}."


# ---------------------------------------------------------------------------
# Arranque
# ---------------------------------------------------------------------------

def _modo_texto() -> str:
    try:
        root = _local_root()
    except RuntimeError as exc:
        return f"github (ESTACION_LOCAL_PATH inválido: {exc})"
    return f"local ({root})" if root is not None else "github"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="mole-mcp — servidor MCP de la Estación IA")
    parser.add_argument("--transport", default="stdio",
                        choices=["stdio", "streamable-http", "sse"],
                        help="Transporte MCP (por defecto: stdio)")
    parser.add_argument("--host", default="127.0.0.1",
                        help="Host para HTTP/SSE (por defecto 127.0.0.1, solo esta máquina)")
    parser.add_argument("--port", type=int, default=8765, help="Puerto para HTTP/SSE")
    parser.add_argument("--permitir-red", action="store_true",
                        help="Permite escuchar fuera de 127.0.0.1. El modo HTTP NO tiene "
                             "contraseña: úsalo solo detrás de Tailscale.")
    args = parser.parse_args(argv)

    if args.transport != "stdio":
        if args.host not in LOOPBACK_HOSTS and not args.permitir_red:
            parser.error(
                f"--host {args.host} expondría tus archivos sin contraseña. Usa "
                "127.0.0.1 o añade --permitir-red si de verdad lo necesitas.")
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        if args.host not in LOOPBACK_HOSTS:
            mcp.settings.transport_security = TransportSecuritySettings(
                allowed_hosts=[f"{args.host}:*", "127.0.0.1:*", "localhost:*"],
                allowed_origins=[f"http://{args.host}:*", "http://127.0.0.1:*",
                                 "http://localhost:*"])
            print("AVISO: mole-mcp escucha fuera de esta máquina y no pide "
                  "contraseña.", file=sys.stderr)
    print(f"mole-mcp {__version__} iniciando (transporte: {args.transport}; "
          f"estacion: {_modo_texto()})", file=sys.stderr)
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
